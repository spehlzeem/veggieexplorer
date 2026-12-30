/** Calendar days as local YYYY-MM-DD keys, so a late dinner never lands on tomorrow. */
export function dayKey(d: Date): string {
  const two = (n: number) => String(n).padStart(2, '0');
  return `${d.getFullYear()}-${two(d.getMonth() + 1)}-${two(d.getDate())}`;
}

export function dayDate(key: string): Date {
  const [y = 1970, m = 1, d = 1] = key.split('-').map(Number);
  return new Date(y, m - 1, d);
}

export function addDays(key: string, n: number): string {
  const d = dayDate(key);
  d.setDate(d.getDate() + n);
  return dayKey(d);
}

/** Weeks run Monday to Sunday. */
export const weekStart = (key: string) => addDays(key, -((dayDate(key).getDay() + 6) % 7));

export const weekday = (key: string) => dayDate(key).toLocaleDateString('en-US', { weekday: 'long' });
export const shortDay = (key: string) => dayDate(key).toLocaleDateString('en-US', { weekday: 'short', month: 'short', day: 'numeric' });
export const monthDay = (key: string) => dayDate(key).toLocaleDateString('en-US', { month: 'long', day: 'numeric' });
