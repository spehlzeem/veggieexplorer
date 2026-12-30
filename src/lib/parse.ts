import { PLANTS } from '../data/plants';
import { RECIPES } from '../data/recipes';
import { SLOTS, withPlants, type MealPlant, type Slot } from './meals';

export interface ParsedMeal {
  dish?: string;
  /** The plants came from our idea of the dish, not from the person. */
  guess: boolean;
  slot?: Slot;
  plants: MealPlant[];
  /** Words that might be a plant we do not know, or might be chicken. */
  unknown: string[];
}

const RAW = ['raw', 'fresh'];
const COOKED = ['cooked', 'roasted', 'roast', 'grilled', 'steamed', 'sauteed', 'fried', 'baked', 'boiled', 'mashed', 'stewed', 'braised', 'pickled', 'refried'];
const FILLER = new Set(
  ('a an the some my our i we ate had eaten eating having of in on for with plus also then bowl plate cup cups handful bit piece pieces side slice slices ' +
    'big small little large lots leftover homemade today yesterday was it this meal ' + [...RAW, ...COOKED].join(' ')).split(' '),
);
const PREP = `(?:(${[...RAW, ...COOKED].join('|')})\\s+)?`;

const plural = (word: string) => (word.endsWith('y') ? `${word.slice(0, -1)}(?:y|ies)` : /(?:s|x|ch|sh)$/.test(word) ? `${word}(?:es)?` : `${word}(?:e?s)?`);
const matcher = (word: string) => new RegExp(`(?<![\\p{L}-])${PREP}${plural(word)}(?![\\p{L}-])`, 'gu');

/** Longest first, so "sweet potato" is never read as "potato". */
const WORDS = PLANTS.flatMap((p) => [p.name, ...p.aliases].map((w) => ({ word: w.toLowerCase(), id: p.id })))
  .sort((a, b) => b.word.length - a.word.length)
  .map(({ word, id }) => ({ id, re: matcher(word) }));

function take(text: string, words: { id: string; re: RegExp }[], rawByDefault: boolean) {
  const found: (MealPlant & { at: number })[] = [];
  let rest = text;
  for (const { id, re } of words)
    rest = rest.replace(re, (hit: string, prep: string | undefined, at: number) => {
      found.push({ id, raw: prep ? RAW.includes(prep) : rawByDefault, at });
      return '|'.repeat(hit.length);
    });
  const plants = withPlants([], found.sort((a, b) => a.at - b.at).map(({ id, raw }) => ({ id, raw })));
  return { plants, rest };
}

export function parseMeal(input: string): ParsedMeal {
  let text = input.toLowerCase().normalize('NFD').replace(/\p{M}/gu, '').replace(/[’']/g, '').replace(/[-–—]/g, ' ');

  const slot = SLOTS.find((s) => new RegExp(`\\b${s}\\b`).test(text)) ?? (/\bsupper\b/.test(text) ? 'dinner' : undefined);
  text = text.replace(new RegExp(`\\b(?:${SLOTS.join('|')}|supper)\\b`, 'g'), ' ');

  const recipe = RECIPES.find((r) => new RegExp(`\\b${r.name}s?\\b`).test(text));
  const extends_ = /\b(?:with|plus)\b/.test(text);
  if (recipe) text = text.replace(new RegExp(`\\b${recipe.name}s?\\b`, 'g'), ' | ');

  const words = recipe ? [...WORDS, ...Object.entries(recipe.means).map(([w, id]) => ({ id, re: matcher(w) }))] : WORDS;
  let wanted: MealPlant[] = [];
  let unwanted: MealPlant[] = [];
  const unknown: string[] = [];
  let leaveOut = false;
  // "without onion or corn, with okra": each cue flips how the words after it are read.
  for (const part of text.split(/\b(with no|without|minus|hold the|no|with|plus|but)\b/)) {
    if (/^(with no|without|minus|hold the|no)$/.test(part)) leaveOut = true;
    else if (/^(with|plus|but)$/.test(part)) leaveOut = false;
    else {
      const { plants, rest } = take(part, words, recipe?.raw ?? false);
      if (leaveOut) unwanted = withPlants(unwanted, plants);
      else {
        wanted = withPlants(wanted, plants);
        for (const phrase of rest.split(/[|,;&+./\n()]+|\b(?:and|or)\b/)) {
          const left = phrase.split(/\s+/).filter((w) => w && !FILLER.has(w) && !/^\d+$/.test(w)).join(' ').trim();
          if (left && !unknown.includes(left)) unknown.push(left);
        }
      }
    }
  }

  // "Tomato cucumber salad" is its own list. "Kale salad" and "salad with corn" build on ours.
  const guess = !!recipe && (extends_ || wanted.length < 2);
  const plants = (guess ? withPlants(wanted, recipe.plants) : wanted).filter((p) => !unwanted.some((u) => u.id === p.id));
  return { ...(recipe && { dish: recipe.name }), guess, ...(slot && { slot }), plants, unknown };
}
