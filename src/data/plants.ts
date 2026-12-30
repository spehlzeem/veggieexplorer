import { STORIED } from './storied';
import type { Plant } from './types';
import { slug, UNWRITTEN } from './unwritten';

export const PLANTS: Plant[] = [...STORIED, ...UNWRITTEN];
const BY_ID = new Map(PLANTS.map((p) => [p.id, p]));

/** A plant the app has never heard of keeps the person's own word for it. */
const CUSTOM = 'mine:';
export const customId = (word: string) => CUSTOM + slug(word);

export function plantById(id: string): Plant {
  const known = BY_ID.get(id);
  if (known) return known;
  const word = id.replace(CUSTOM, '').replace(/-/g, ' ');
  return { id, name: word.charAt(0).toUpperCase() + word.slice(1), aliases: [] };
}
