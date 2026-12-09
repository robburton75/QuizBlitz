import React from 'react';
import { fillTemplate } from '../utils/text';
import { FittedText } from './FittedText';
import { ProgressIndicator } from './ProgressIndicator';
import { useQuizTheme } from './ThemeProvider';

/**
 * QuestionHeader
 *
 * "Question N of M" label (template from config.labels.questionCounter) above
 * the ProgressIndicator. Shared by QuestionScreen and AnswerReveal so the
 * header stays visually anchored across the cut.
 */
export interface QuestionHeaderProps {
  index: number;
  total: number;
  progress: number;
  answered: boolean;
  width: number;
}

export const QuestionHeader: React.FC<QuestionHeaderProps> = ({ index, total, progress, answered, width }) => {
  const { labels } = useQuizTheme();
  const counter = fillTemplate(labels.questionCounter, { current: index + 1, total });
  return (
    <div className="question-header">
      <FittedText
        text={counter}
        role="label"
        font="heading"
        maxWidth={width}
        uppercase
        letterSpacingEm={0.12}
        className="question-counter"
      />
      <ProgressIndicator total={total} currentIndex={index} progress={progress} answered={answered} />
    </div>
  );
};
