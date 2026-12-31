const PATHS = {
  left: 'M12.5 4.5 L7 10 L12.5 15.5',
  right: 'M7.5 4.5 L13 10 L7.5 15.5',
  close: 'M5 5 L15 15 M15 5 L5 15',
  search: 'M8.8 14.1 A5.3 5.3 0 1 0 8.8 3.5 A5.3 5.3 0 0 0 8.8 14.1 M12.7 12.7 L16.8 16.8',
  plus: 'M10 4.5 V15.5 M4.5 10 H15.5',
  check: 'M4 10.5 L8.2 14.5 L16 6',
};
export const Icon = ({ name }: { name: keyof typeof PATHS }) => (
  <svg className="icon" width="20" height="20" viewBox="0 0 20 20" aria-hidden="true"><path d={PATHS[name]} fill="none" stroke="currentColor" strokeWidth="1.6" strokeLinecap="round" strokeLinejoin="round" /></svg>
);

export const Seed = () => (
  <svg className="seed-mark" width="20" height="20" viewBox="0 0 20 20" aria-hidden="true">
    <path d="M4 12 C4 6.5 9 4 16 5 C17 11 13.5 16 8.5 15.8 C5.5 15.6 4 14.2 4 12Z" fill="#c9a36f" />
    <path d="M6 13 C8.5 12 11.5 9.5 13.5 7" fill="none" stroke="#7f5c36" strokeWidth="1.2" strokeLinecap="round" />
  </svg>
);

/** The mark beside the name: a seed until something is logged, then a sprout that fills out toward thirty. */
export function Mark({ growth }: { growth: number }) {
  if (!growth) return <Seed />;
  return (
    <svg className="sprout" width="30" height="30" viewBox="0 0 40 40" aria-hidden="true">
      <g style={{ transform: `scale(${0.6 + 0.4 * growth})` }}>
        <path d="M19 37 Q19 18 30 11" fill="none" stroke="#5d7f3c" strokeWidth="3" strokeLinecap="round" />
        <path d="M21 23 Q16 5 39 3 Q38 24 21 23" fill="#5f8a41" />
        <path d="M18 29 Q1 29 1 10 Q21 12 18 29" fill="#47702f" />
      </g>
    </svg>
  );
}
