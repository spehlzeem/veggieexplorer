import type { MealPlant } from '../lib/meals';

export interface Recipe {
  name: string;
  plants: MealPlant[];
  /** Raw is the usual way to eat what is in it. */
  raw: boolean;
  /** Loose words that are clear in this dish and vague outside it. */
  means: Record<string, string>;
}

const all = (raw: boolean, ...ids: string[]): MealPlant[] => ids.map((id) => ({ id, raw }));

/** A first guess at what is in a dish. People take out what was not in theirs. */
export const RECIPES: Recipe[] = [
  { name: 'salad', raw: true, plants: all(true, 'lettuce', 'radish', 'cucumber', 'tomato', 'carrot'), means: { greens: 'lettuce', peppers: 'pepper', pepper: 'pepper' } },
  { name: 'burrito', raw: false, plants: all(false, 'bean', 'corn', 'pepper', 'onion', 'cilantro', 'avocado'), means: { beans: 'bean', bean: 'bean', peppers: 'pepper', pepper: 'pepper' } },
];
