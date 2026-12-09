/**
 * The fact check inside a quiz-set build (npm run db:export). Every question going into a video is checked again
 * now, with the options the video will actually show, so what is published is right on the day it is built:
 *
 *  - the answer is confirmed (or at least not contradicted) by a source,
 *  - no wrong option shown is also a right answer (such an option is replaced),
 *  - time-sensitive questions ("current", "record", "has won") must be confirmed now, or by a person recently,
 *  - a question that fails is swapped for another one (also checked), the video is dropped, or the export stops,
 *    as set in config/factcheck.config.json (build.onFail).
 * When a source is down the last successful result is used (build.onSourceError), so an outage does not stop a build.
 */
import type { Pool, Sql } from '../db/lib/db';
import type { BuildSettings } from './config';
import { loadQuestionsById, recordChecks, type BankQuestion } from './db';
import type { CheckOutcome, FactChecker } from './engine';
import { key } from './text';

export interface BuildCheckEvent {
  video: string;
  position: number;
  questionId: number;
  question: string;
  answer: string;
  status: string;
  action: 'kept' | 'kept-warning' | 'options-replaced' | 'swapped' | 'video-cancelled' | 'failed';
  detail?: string;
  replacementId?: number;
}

export interface BuildCheckResult {
  checked: number;
  events: BuildCheckEvent[];
  cancelledVideoIds: number[];
}

interface VideoRow {
  VideoId: number;
  OutputName: string;
  Status: string;
  Position: number;
  QuestionId: number;
  Shown: string | null;
}

const loadVideo = async (sql: Sql, pool: Pool, videoId: number) => {
  const res = await pool.request().input('VideoId', sql.Int, videoId).query<VideoRow>(`
    SELECT v.VideoId, v.OutputName, Status = s.Code, vq.Position, vq.QuestionId,
           Shown = (SELECT N'[' + STRING_AGG(N'"' + STRING_ESCAPE(a.AnswerText, 'json') + N'"', N',') + N']'
                    FROM video.VideoQuestionOption AS o JOIN content.Answer AS a ON a.AnswerId = o.AnswerId
                    WHERE o.VideoId = vq.VideoId AND o.Position = vq.Position)
    FROM video.Video AS v
    JOIN ref.VideoStatus AS s ON s.VideoStatusId = v.VideoStatusId
    JOIN video.VideoQuestion AS vq ON vq.VideoId = v.VideoId
    WHERE v.VideoId = @VideoId ORDER BY vq.Position`);
  return res.recordset;
};

type Verdict = { ok: true; warning?: string } | { ok: false; reason: string };

/** Whether a question may stay in the video, given this check and its history. */
export const judge = (o: CheckOutcome, q: BankQuestion, rules: BuildSettings, now = new Date()): Verdict => {
  const manualOk = !!q.manualVerifiedUntil && q.manualVerifiedUntil > now;
  if (o.status === 'SourceError') {
    if (rules.onSourceError === 'allow') return { ok: true, warning: `source unavailable (${o.detail})` };
    if (rules.onSourceError === 'swap') return { ok: false, reason: `source unavailable (${o.detail})` };
    // use-last-result
    if (manualOk) return { ok: true, warning: 'source unavailable; confirmed by a person' };
    const fresh = q.checkedAt && now.getTime() - q.checkedAt.getTime() <= rules.staleAfterDays * 86_400_000;
    if (q.status && fresh && q.status !== 'SourceError' && !rules.block.includes(q.status)) {
      if (o.timeSensitive && rules.timeSensitiveRequireVerified && q.status !== 'Verified')
        return { ok: false, reason: 'time-sensitive, source unavailable and not verified recently' };
      return { ok: true, warning: `source unavailable; last check ${q.status} on ${q.checkedAt!.toISOString().slice(0, 10)}` };
    }
    if (o.timeSensitive) return { ok: false, reason: 'time-sensitive and the source is unavailable' };
    if (q.status && rules.block.includes(q.status)) return { ok: false, reason: `last check was ${q.status}` };
    return { ok: true, warning: 'source unavailable and no recent check' };
  }
  if (rules.block.includes(o.status) && !manualOk) return { ok: false, reason: o.detail ?? o.status };
  if (o.timeSensitive && rules.timeSensitiveRequireVerified && o.status !== 'Verified' && !manualOk)
    return { ok: false, reason: `time-sensitive and ${o.status === 'ManualCheck' ? 'needs a manual check' : `not confirmed (${o.status})`}` };
  if (o.status === 'Unconfirmed') return { ok: true, warning: o.detail };
  return { ok: true };
};

export const factCheckVideos = async (
  sql: Sql,
  pool: Pool,
  checker: FactChecker,
  videoIds: number[],
  log: (line: string) => void = console.log,
): Promise<BuildCheckResult> => {
  const rules = checker.cfg.build;
  const enforce = rules.mode === 'enforce';
  const result: BuildCheckResult = { checked: 0, events: [], cancelledVideoIds: [] };

  for (const videoId of videoIds) {
    const rows = await loadVideo(sql, pool, videoId);
    if (!rows.length) continue;
    const { OutputName: video, Status: videoStatus } = rows[0];
    const canChange = enforce && videoStatus === 'Planned';
    let cancelled = false;

    for (const row of rows) {
      if (cancelled) break;
      const tried: number[] = [];
      let questionId = row.QuestionId;
      let swaps = 0;
      let optionFixes = 0;

      for (;;) {
        const q = (await loadQuestionsById(sql, pool, [questionId])).get(questionId)!;
        const shown = (await loadVideo(sql, pool, videoId)).find((r) => r.Position === row.Position);
        const displayed: string[] = shown?.Shown ? JSON.parse(shown.Shown) : [];
        const wrong = displayed.filter((o) => key(o) !== key(q.answer));
        const o = await checker.check({ ...q, wrongOptions: wrong });
        result.checked++;

        // Store the result against the question. A clash with a wrong answer borrowed from another question is
        // about this video, not the question; a clash with the question's own wrong options is the question's.
        const ownClash = (o.conflictingOptions ?? []).some((c) => (q.wrongOptions ?? []).some((w) => key(w) === key(c)));
        const stored = o.answerVerified && !ownClash ? 'Verified' : o.status;
        await recordChecks(sql, pool, [{ questionId, outcome: o, answer: q.answer, videoId, status: stored }], 'build');

        const event = (action: BuildCheckEvent['action'], detail?: string, replacementId?: number) => {
          result.events.push({ video, position: row.Position, questionId, question: q.question, answer: q.answer, status: o.status, action, detail, replacementId });
          if (action !== 'kept') log(`  ${video} Q${row.Position}: ${action} - ${q.question} [${q.answer}]${detail ? ` - ${detail}` : ''}`);
        };

        // A wrong option that is also right: replace the option, keep the question.
        if (o.answerVerified && o.conflictingOptions?.length && rules.checkWrongOptions && !ownClash) {
          if (canChange && optionFixes < 3) {
            for (const bad of o.conflictingOptions)
              await pool
                .request()
                .input('VideoId', sql.Int, videoId)
                .input('Position', sql.TinyInt, row.Position)
                .input('AnswerText', sql.NVarChar(200), bad)
                .input('Exclude', sql.NVarChar(sql.MAX), JSON.stringify(o.conflictingOptions))
                .execute('video.usp_ReplaceVideoOption');
            optionFixes++;
            event('options-replaced', `also right: ${o.conflictingOptions.join(', ')}`);
            continue; // check again with the new options
          }
          event('kept-warning', `wrong option(s) also right: ${o.conflictingOptions.join(', ')}`);
          break;
        }

        const verdict = judge(
          stored === 'Verified' && o.status === 'Disputed' ? { ...o, status: 'Verified' } : o,
          q,
          rules,
        );
        if (verdict.ok) {
          event(verdict.warning ? 'kept-warning' : 'kept', verdict.warning);
          break;
        }
        if (!canChange) {
          event('kept-warning', `${verdict.reason}${enforce ? ` (video is ${videoStatus}, not changed)` : ''}`);
          break;
        }
        if (rules.onFail === 'fail') {
          event('failed', verdict.reason);
          throw new Error(`Fact check failed for ${video} question ${row.Position}: ${q.question} [${q.answer}]: ${verdict.reason}`);
        }
        if (rules.onFail === 'swap' && swaps < rules.maxSwapsPerQuestion) {
          tried.push(questionId);
          const res = await pool
            .request()
            .input('VideoId', sql.Int, videoId)
            .input('Position', sql.TinyInt, row.Position)
            .input('ExcludeQuestionIds', sql.NVarChar(sql.MAX), JSON.stringify(tried))
            .output('NewQuestionId', sql.Int)
            .execute('video.usp_ReplaceVideoQuestion');
          const replacement = res.output.NewQuestionId as number | null;
          if (replacement) {
            swaps++;
            event('swapped', verdict.reason, replacement);
            questionId = replacement;
            optionFixes = 0;
            continue;
          }
        }
        // Skip mode, out of swaps or no replacement left: drop the video.
        event('video-cancelled', `${verdict.reason}${rules.onFail === 'swap' ? '; no suitable replacement' : ''}`);
        await pool
          .request()
          .input('OutputName', sql.VarChar(100), video)
          .input('StatusCode', sql.VarChar(20), 'Cancelled')
          .input('Notes', sql.NVarChar(1000), `Fact check: ${verdict.reason}`.slice(0, 1000))
          .execute('video.usp_SetVideoStatus');
        result.cancelledVideoIds.push(videoId);
        cancelled = true;
        break;
      }
    }
  }
  return result;
};
