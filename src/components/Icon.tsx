const PATHS = {
  left: 'M12.5 4.5 L7 10 L12.5 15.5',
  down: 'M4.5 7.5 L10 13 L15.5 7.5',
  right: 'M7.5 4.5 L13 10 L7.5 15.5',
  close: 'M5 5 L15 15 M15 5 L5 15',
  search: 'M8.8 14.1 A5.3 5.3 0 1 0 8.8 3.5 A5.3 5.3 0 0 0 8.8 14.1 M12.7 12.7 L16.8 16.8',
  arrow: 'M3 10 H17 M11 4 L17 10 L11 16',
  plus: 'M10 4 V16 M4 10 H16',
  check: 'M3.5 10 L8 14.5 L16.5 5.5',
  swap: 'M3 6 H5 C9 6 11 14 15 14 H18 M15 11 L18 14 L15 17 M3 14 H5 Q6.5 14 8 12 M12 8 Q13.5 6 15 6 H18 M15 3 L18 6 L15 9',
  breakfast: 'M2 13 H18 M6 13 A4 4 0 0 1 14 13 M10 3 V5.5 M3 6 L5 8 M17 6 L15 8 M5 16 H15',
  lunch: 'M10 2 V4 M3 10 H1 M19 10 H17 M10 16 V18 M4 4 L5.5 5.5 M16 4 L14.5 5.5 M4 16 L5.5 14.5 M16 16 L14.5 14.5 M14 10 A4 4 0 1 1 6 10 A4 4 0 1 1 14 10',
  dinner: 'M16.8 12 A7 7 0 0 1 8 3.2 A7.2 7.2 0 1 0 16.8 12Z M14 2 V7 M11.5 4.5 H16.5',
  snack: 'M10 7 C1 2 2 15 7 17 Q8 17.5 10 16.5 Q12 17.5 13 17 C18 15 19 2 10 7 M10 7 Q10 2 14 2 Q14 5 10 5 M10 7 L7 3',
  leaf: 'M3 17 Q7 11 13 8 M5 14 C0 5 12 6 17 2 Q18 18 5 14Z',
  book: 'M10 6 Q6 3 2 4 V15 Q6 14 10 17 Q14 14 18 15 V4 Q14 3 10 6 V17',
  calendar: 'M4 4 H16 Q18 4 18 6 V15 Q18 17 16 17 H4 Q2 17 2 15 V6 Q2 4 4 4 M6 2 V6 M14 2 V6 M2 8 H18 M6 12 H9',
};
export const Icon = ({ name }: { name: keyof typeof PATHS }) => (
  <svg className="icon" width="20" height="20" viewBox="0 0 20 20" aria-hidden="true"><path d={PATHS[name]} fill="none" stroke="currentColor" strokeWidth="1.6" strokeLinecap="round" strokeLinejoin="round" /></svg>
);

export function Sprout() {
  return (
    <svg aria-hidden="true" className="sprout" width="38" height="38" viewBox="0 0 40 40">
      <path d="M19 35 Q19 18 30 11" fill="none" stroke="currentColor" strokeWidth="3" strokeLinecap="round" />
      <path d="M21 23 Q16 5 39 3 Q38 24 21 23" fill="#60963b" />
      <path d="M21 23 Q35 24 39 3 Q32 15 21 23 M19 30 Q1 29 1 10 Q21 12 19 30" fill="currentColor" />
      <path d="M18 29 Q13 17 1 10 Q20 11 18 29" fill="#82b445" />
    </svg>
  );
}
