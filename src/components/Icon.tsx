const PATHS = {
  left: 'M12.5 4.5 L7 10 L12.5 15.5',
  right: 'M7.5 4.5 L13 10 L7.5 15.5',
  close: 'M5 5 L15 15 M15 5 L5 15',
  search: 'M8.8 14.1 A5.3 5.3 0 1 0 8.8 3.5 A5.3 5.3 0 0 0 8.8 14.1 M12.7 12.7 L16.8 16.8',
};
export const Icon = ({ name }: { name: keyof typeof PATHS }) => (
  <svg className="icon" width="20" height="20" viewBox="0 0 20 20" aria-hidden="true"><path d={PATHS[name]} fill="none" stroke="currentColor" strokeWidth="1.6" strokeLinecap="round" strokeLinejoin="round" /></svg>
);
