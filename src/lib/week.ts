import { addDays, weekStart } from './days';
import { byTime, type Meal } from './meals';

export const GOAL = 30;

/** Every different plant eaten in the week of `day`, with the meal that first brought it in. */
export function plantsThisWeek(meals: Meal[], day: string): Map<string, Meal> {
  const from = weekStart(day);
  const to = addDays(from, 6);
  const first = new Map<string, Meal>();
  for (const meal of meals.filter((m) => m.date >= from && m.date <= to).sort(byTime))
    for (const { id } of meal.plants) if (!first.has(id)) first.set(id, meal);
  return first;
}
