import { GARDEN_STORIES } from './gardenStories';
import { MARKET_STORIES } from './marketStories';
import { ORCHARD_STORIES } from './orchardStories';
import { SPICE_STORIES } from './spiceStories';
import { FIRST_STORIES } from './storied';
import type { Plant } from './types';
import { slug, UNWRITTEN } from './unwritten';

/** Plants with a drawing in src/art/plants and a written story. */
export const STORIED: Plant[] = [...FIRST_STORIES, ...GARDEN_STORIES, ...MARKET_STORIES, ...SPICE_STORIES, ...ORCHARD_STORIES];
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

/** Other plants with stories in the same botanical family. */
export function cousins(id: string): Plant[] {
  const family = plantById(id).story?.family;
  return family ? STORIED.filter((p) => p.id !== id && p.story?.family === family) : [];
}
