import { memo } from 'react';
import narrow from '../art/vine-narrow.json';
import wide from '../art/vine-wide.json';

interface Shape {
  viewBox: string;
  rope: string;
  knots: { bud: string; leaf: string; x: number; y: number }[];
}

/** One rope, its knots, and the stem and leaves over the ones already climbed. */
export function VineShape({ shape, grown, className, children }: { shape: Shape; grown: number; className: string; children?: React.ReactNode }) {
  return (
    <svg className={className} viewBox={shape.viewBox}>
      <g aria-hidden="true">
        <g dangerouslySetInnerHTML={{ __html: shape.rope }} />
        {shape.knots.map((k, i) => i >= grown && <g key={i} dangerouslySetInnerHTML={{ __html: k.bud }} />)}
        {shape.knots.map((k, i) => i < grown && (
          <g key={i} className="unfurl" style={{ transformOrigin: `${k.x}px ${k.y}px` }} dangerouslySetInnerHTML={{ __html: k.leaf }} />
        ))}
      </g>
      {children}
    </svg>
  );
}

/** The week in one line: thirty knots in a length of twine. */
export const Vine = memo(function Vine({ grown }: { grown: number }) {
  return (
    <div className="vine" aria-hidden="true">
      <VineShape shape={wide} grown={grown} className="wide" />
      <VineShape shape={narrow} grown={grown} className="narrow" />
    </div>
  );
});
