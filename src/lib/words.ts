const lower = (n: string) => (n.startsWith('Brussels') ? n : n.toLowerCase());
/** "Onion, corn and radish": the first word keeps its capital, the rest read as a sentence. */
export function list(names: string[]): string {
  const words = names.map((n, i) => (i ? lower(n) : n));
  return words.length < 2 ? words.join('') : `${words.slice(0, -1).join(', ')} and ${words.at(-1)}`;
}
/** The same, for the middle of a sentence. */
export const listInside = (names: string[]) => list(names.map(lower));
export const sentenceCase = (s: string) => s.charAt(0).toUpperCase() + s.slice(1);
