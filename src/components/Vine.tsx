import { memo } from 'react';
import narrow from '../art/vine-narrow.json';
import wide from '../art/vine-wide.json';

const SHAPES = [['wide', wide], ['narrow', narrow]] as const;

/** Thirty knots in a length of twine. Each plant grows the vine over one more. */
export const Vine = memo(function Vine({ grown }: { grown: number }) {
  return (
    <div className="vine" aria-hidden="true">
      {SHAPES.map(([name, shape]) => (
        <svg key={name} className={`vine-${name}`} viewBox={shape.viewBox}>
          <g dangerouslySetInnerHTML={{ __html: shape.rope }} />
          {shape.knots.map((k, i) => i >= grown && <g key={i} dangerouslySetInnerHTML={{ __html: k.bud }} />)}
          {shape.knots.map((k, i) => i < grown && (
            <g key={i} className="unfurl" style={{ transformOrigin: `${k.x}px ${k.y}px` }} dangerouslySetInnerHTML={{ __html: k.leaf }} />
          ))}
        </svg>
      ))}
    </div>
  );
});
