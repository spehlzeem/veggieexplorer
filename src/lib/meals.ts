export const SLOTS = ['breakfast', 'lunch', 'dinner', 'snack'] as const;
export type Slot = (typeof SLOTS)[number];

export interface MealPlant {
  id: string;
  raw: boolean;
}

export interface Meal {
  id: string;
  /** Local calendar day, as YYYY-MM-DD. */
  date: string;
  slot: Slot;
  /** The dish, when the person named one we know. */
  dish?: string;
  /** True while the plants are still our guess at the dish. */
  guess?: boolean;
  plants: MealPlant[];
  createdAt: number;
}

export const mealName = (m: Meal) => m.dish ?? m.slot;

export function slotForHour(hour: number): Slot {
  if (hour >= 4 && hour < 11) return 'breakfast';
  if (hour >= 11 && hour < 15) return 'lunch';
  if (hour >= 17 && hour < 22) return 'dinner';
  return 'snack';
}

export const byTime = (a: Meal, b: Meal) =>
  a.date.localeCompare(b.date) || SLOTS.indexOf(a.slot) - SLOTS.indexOf(b.slot) || a.createdAt - b.createdAt;

/** Adds plants without repeating any already there. */
export function withPlants(plants: MealPlant[], extra: MealPlant[]): MealPlant[] {
  const out = [...plants];
  for (const p of extra) if (!out.some((o) => o.id === p.id)) out.push(p);
  return out;
}
