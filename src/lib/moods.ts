import { plantById } from '../data/plants';
import type { Plant, Pull } from '../data/types';
import type { MealPlant } from './meals';
import { list } from './words';

export const DOSHAS = [
  { id: 'vata', name: 'Vata', element: 'wind', remedy: 'Try something warm, oily, sour or salty with it.' },
  { id: 'pitta', name: 'Pitta', element: 'fire', remedy: 'Try something cool, sweet or bitter with it.' },
  { id: 'kapha', name: 'Kapha', element: 'earth and water', remedy: 'Try something light, warm or spicy with it.' },
] as const;
export type DoshaId = (typeof DOSHAS)[number]['id'];

export type Mood = 'asleep' | 'calm' | 'awake';
const VALUE = { '-': -1, '0': 0, '+': 1 } as const;
/** Average pull at or past which a creature falls asleep, wakes, or is wide awake. Our own rule, not a classical one. */
const ASLEEP = -0.3;
const AWAKE = 0.12;
const WIDE = 0.3;

export function pullOf(plant: Plant, raw: boolean): Pull | undefined {
  return raw ? (plant.pull?.raw ?? plant.pull?.cooked) : (plant.pull?.cooked ?? plant.pull?.raw);
}

export const pulls = (pull: Pull) => [...pull].map((c) => VALUE[c as keyof typeof VALUE]);

export function moodOf(value: number): { mood: Mood; word: string } {
  if (value <= ASLEEP) return { mood: 'asleep', word: 'asleep' };
  if (value < AWAKE) return { mood: 'calm', word: 'calm' };
  return { mood: 'awake', word: value >= WIDE ? 'wide awake' : 'restless' };
}

export interface Reading {
  values: [number, number, number];
  says: string;
}

export function readMeal(plants: MealPlant[]): Reading {
  const known = plants.flatMap(({ id, raw }) => {
    const plant = plantById(id);
    const pull = pullOf(plant, raw);
    return pull ? [{ plant, pull: pulls(pull) }] : [];
  });
  if (!plants.length) return { values: [0, 0, 0], says: 'Nothing planted yet, so all three are waiting to see what you bring.' };
  if (!known.length) return { values: [0, 0, 0], says: 'No dosha chart covers these plants yet, so the three are keeping quiet. They still count toward your thirty.' };

  const values = [0, 1, 2].map((i) => known.reduce((t, k) => t + (k.pull[i] ?? 0), 0) / known.length) as Reading['values'];
  const top = values.indexOf(Math.max(...values));
  const dosha = DOSHAS[top]!;
  if (values[top]! < AWAKE) return { values, says: 'All three are at ease with this meal. Enjoy it.' };

  const sentence = (sign: number, one: string, several: string) => {
    const who = known.filter((k) => k.pull[top] === sign).map((k) => k.plant);
    if (!who.length) return '';
    return `${list(who.map((p) => p.name))} ${who.length > 1 || who[0]!.many ? several : one}`;
  };
  const stirs = sentence(1, 'stirs', 'stir');
  const settles = sentence(-1, 'settles', 'settle');
  return { values, says: `${stirs} ${dosha.name}, the ${dosha.element}. ${settles ? `${settles} it. ` : ''}${dosha.remedy}` };
}
