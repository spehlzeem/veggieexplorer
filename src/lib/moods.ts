import { plantById } from '../data/plants';
import type { Plant, Pull } from '../data/types';
import type { MealPlant } from './meals';
import { list } from './words';

export const DOSHAS = [
  {
    id: 'vata', name: 'Vata', element: 'wind', remedy: 'Something warm, oily, sour or salty would steady it.',
    about: 'Air and space: light, dry, cold and quick. Raw, dry and bitter foods stir it. Warm, moist, sour and salty foods settle it.',
  },
  {
    id: 'pitta', name: 'Pitta', element: 'fire', remedy: 'Something cool, sweet or bitter would steady it.',
    about: 'Fire with a little water: hot, sharp and intense. Pungent, sour and salty foods stir it. Cool, sweet and bitter foods settle it.',
  },
  {
    id: 'kapha', name: 'Kapha', element: 'earth and water', remedy: 'Something light, warm or pungent would steady it.',
    about: 'Earth and water: heavy, cool, moist and steady. Sweet, rich and salty foods stir it. Light, pungent and bitter foods settle it.',
  },
] as const;
export type DoshaId = (typeof DOSHAS)[number]['id'];

export type Mood = 'asleep' | 'calm' | 'restless' | 'awake';
export const MOOD_WORD: Record<Mood, string> = { asleep: 'asleep', calm: 'calm', restless: 'restless', awake: 'wide awake' };

/** -1 settles, 0 is mild, 1 stirs. */
export type Sign = -1 | 0 | 1;
const SIGN: Record<string, Sign> = { '-': -1, '0': 0, '+': 1 };
export const signs = (pull: Pull) => [...pull].map((c) => SIGN[c] ?? 0) as [Sign, Sign, Sign];

export function pullOf(plant: Plant, raw: boolean): Pull | undefined {
  return raw ? (plant.pull?.raw ?? plant.pull?.cooked) : (plant.pull?.cooked ?? plant.pull?.raw);
}

/** Whether a plant's chart reading changes with cooking. */
export const changesWithHeat = (plant: Plant) => !!plant.pull?.cooked && !!plant.pull.raw;

/** One plant on its own. */
export const moodOfSign = (sign: Sign): Mood => (sign < 0 ? 'asleep' : sign > 0 ? 'awake' : 'calm');

/**
 * A whole meal, by how many of its plants stir a dosha. A quarter makes it restless and half
 * wakes it fully. It sleeps only when nothing stirs it and most plants settle it.
 * Averages hid this: one mild salad leaf could cancel a chili. Our own rule, not a classical one.
 */
function moodOfMeal(all: Sign[]): Mood {
  if (!all.length) return 'calm';
  const share = (sign: Sign) => all.filter((s) => s === sign).length / all.length;
  if (share(1) >= 0.5) return 'awake';
  if (share(1) >= 0.25) return 'restless';
  return share(1) === 0 && share(-1) >= 0.75 ? 'asleep' : 'calm';
}

export interface Reading {
  moods: [Mood, Mood, Mood];
  says: string;
}

export function readMeal(plants: MealPlant[]): Reading {
  const known = plants.flatMap(({ id, raw }) => {
    const plant = plantById(id);
    const pull = pullOf(plant, raw);
    return pull ? [{ plant, signs: signs(pull) }] : [];
  });
  const at = (i: number) => known.map((k) => k.signs[i] ?? 0);
  const moods = [moodOfMeal(at(0)), moodOfMeal(at(1)), moodOfMeal(at(2))] as Reading['moods'];
  if (!plants.length) return { moods, says: '' };
  if (!known.length) return { moods, says: 'No dosha chart covers these plants. They still count toward your thirty.' };

  const who = (i: number, sign: Sign) => known.filter((k) => k.signs[i] === sign).map((k) => k.plant);
  const stirrers = [0, 1, 2].map((i) => who(i, 1).length);
  const top = stirrers.indexOf(Math.max(...stirrers));
  const dosha = DOSHAS[top]!;
  const say = (them: Plant[], one: string, several: string) => `${list(them.map((p) => p.name))} ${them.length > 1 || them[0]!.many ? several : one}`;
  const stir = who(top, 1);
  if (!stir.length) return { moods, says: 'A settled meal. Nothing in it stirs any of the three.' };
  if (moods[top] === 'calm') return { moods, says: `A settled meal overall. ${say(stir, 'stirs', 'stir')} ${dosha.name.toLowerCase()} a little.` };
  const settle = who(top, -1);
  return { moods, says: `${say(stir, 'stirs', 'stir')} ${dosha.name.toLowerCase()}. ${settle.length ? `${say(settle, 'settles', 'settle')} it. ` : ''}${dosha.remedy}` };
}
