import React from 'react';
import { interpolateColors } from 'remotion';
import { useQuizTheme } from './ThemeProvider';

/**
 * ProgressIndicator
 *
 * One segment per question. Completed questions are filled with the success
 * colour, the current question fills with the primary colour according to
 * `progress` (0-1, e.g. countdown progress), upcoming ones stay empty.
 */
export interface ProgressIndicatorProps {
  /** Total number of questions. */
  total: number;
  /** Zero-based index of the current question. */
  currentIndex: number;
  /** 0-1 fill of the current segment. */
  progress: number;
  /** When true the current segment is shown as answered (success colour). */
  answered?: boolean;
}

export const ProgressIndicator: React.FC<ProgressIndicatorProps> = ({ total, currentIndex, progress, answered = false }) => {
  const { theme } = useQuizTheme();
  return (
    <div className="progress">
      {new Array(total).fill(0).map((_, i) => {
        let fill = 0;
        let color = theme.colors.primary;
        if (i < currentIndex) {
          fill = 1;
          color = theme.colors.success;
        } else if (i === currentIndex) {
          fill = Math.max(0, Math.min(1, progress));
          color = answered
            ? interpolateColors(fill, [0, 1], [theme.colors.primary, theme.colors.success])
            : theme.colors.primary;
        }
        return (
          <div key={i} className="progress__segment">
            <div className="progress__fill" style={{ width: `${fill * 100}%`, background: color }} />
          </div>
        );
      })}
    </div>
  );
};
