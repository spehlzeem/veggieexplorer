import { byTime, withPlants, type Meal, type MealPlant, type Slot } from './meals';

/** Every change here is a pure edit of the whole diary, so it can be undone. */
const inSlot = (all: Meal[], day: string, slot: Slot) => all.filter((m) => m.date === day && m.slot === slot).sort(byTime);

export interface Plate {
  plants: MealPlant[];
  dish?: string;
  /** The plants are still our idea of the dish. */
  guess: boolean;
}

export function plateAt(all: Meal[], day: string, slot: Slot): Plate {
  const meals = inSlot(all, day, slot);
  const dish = meals.map((m) => m.dish).filter(Boolean).join(' and ');
  return { plants: withPlants([], meals.flatMap((m) => m.plants)), guess: meals.some((m) => m.guess), ...(dish && { dish }) };
}

const newId = () => globalThis.crypto?.randomUUID?.() ?? `${Date.now()}-${Math.random().toString(36).slice(2)}`;

export function addTo(all: Meal[], day: string, slot: Slot, plants: MealPlant[], dish?: string, guess = false): Meal[] {
  const already = plateAt(all, day, slot).plants;
  const fresh = plants.filter((p) => !already.some((a) => a.id === p.id));
  const last = inSlot(all, day, slot).at(-1);
  // A second dish at the same sitting keeps its own name.
  if (!last || (dish && last.dish && last.dish !== dish))
    return [...all, { id: newId(), date: day, slot, plants: fresh, createdAt: Date.now(), ...(dish && { dish }), ...(guess && { guess: true }) }];
  return all.map((m) => (m.id === last.id ? { ...m, plants: [...m.plants, ...fresh], ...(dish && { dish }), ...(guess && { guess: true }) } : m));
}

const edit = (all: Meal[], day: string, slot: Slot, change: (m: Meal) => Meal | undefined) =>
  all.flatMap((m) => (m.date === day && m.slot === slot ? (change(m) ?? []) : m));

export const removeFrom = (all: Meal[], day: string, slot: Slot, id: string) =>
  edit(all, day, slot, (m) => {
    const { guess: _guess, ...rest } = m;
    const plants = m.plants.filter((p) => p.id !== id);
    return plants.length ? { ...rest, plants } : undefined;
  });

export const prepareIn = (all: Meal[], day: string, slot: Slot, id: string, raw: boolean) =>
  edit(all, day, slot, (m) => ({ ...m, plants: m.plants.map((p) => (p.id === id ? { ...p, raw } : p)) }));

export const clearSlot = (all: Meal[], day: string, slot: Slot) => edit(all, day, slot, () => undefined);
export const moveSlot = (all: Meal[], day: string, from: Slot, to: Slot) => edit(all, day, from, (m) => ({ ...m, slot: to }));

/** The most recent earlier day with something at this sitting. */
export function lastTime(all: Meal[], day: string, slot: Slot): { day: string; plate: Plate } | undefined {
  const days = all.filter((m) => m.slot === slot && m.date < day && m.plants.length).map((m) => m.date).sort();
  const last = days.at(-1);
  return last ? { day: last, plate: plateAt(all, last, slot) } : undefined;
}
