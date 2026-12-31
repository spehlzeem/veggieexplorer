import { memo } from 'react';
import left from '../art/vine-left.json';
import narrow from '../art/vine-narrow.json';
import right from '../art/vine-right.json';
import top from '../art/vine-top.json';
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
          <g key={i} className="unfurl" style={{ transformOrigin: `${k.x}px ${k.y}px`, animationDelay: `${i * 40}ms` }} dangerouslySetInnerHTML={{ __html: k.leaf }} />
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

const LEFT = left.knots.length;
const TOP = top.knots.length;

/** On a wide screen the same thirty knots go around the page: up one side, across, and down the other. */
export const FrameTop = memo(function FrameTop({ grown }: { grown: number }) {
  return (
    <div className="vine framed" aria-hidden="true">
      <VineShape shape={top} grown={grown - LEFT} className="top-strand" />
      <VineShape shape={wide} grown={grown} className="wide" />
      <VineShape shape={narrow} grown={grown} className="narrow" />
    </div>
  );
});
export const FrameSides = memo(function FrameSides({ grown }: { grown: number }) {
  return (
    <div className="sides" aria-hidden="true">
      <VineShape shape={left} grown={grown} className="left" />
      <VineShape shape={right} grown={grown - LEFT - TOP} className="right" />
    </div>
  );
});
