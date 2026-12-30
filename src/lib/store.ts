import { useSyncExternalStore } from 'react';
import { SLOTS, type Meal } from './meals';

const KEY = 'veggie-explorer';
const VERSION = 1;

export interface Saved {
  meals: Meal[];
  /** Set when the browser refused to save, or when saved data could not be read. */
  trouble?: 'not-saving' | 'unreadable';
}

const isMeal = (m: unknown): m is Meal => {
  const x = m as Meal;
  return (
    !!x && typeof x.id === 'string' && /^\d{4}-\d{2}-\d{2}$/.test(x.date) && SLOTS.includes(x.slot) && typeof x.createdAt === 'number' &&
    Array.isArray(x.plants) && x.plants.every((p) => !!p && typeof p.id === 'string' && typeof p.raw === 'boolean')
  );
};

function read(): Saved {
  let text: string | null = null;
  try {
    text = localStorage.getItem(KEY);
  } catch {
    return { meals: [], trouble: 'not-saving' };
  }
  if (!text) return { meals: [] };
  try {
    const data = JSON.parse(text) as { version?: number; meals?: unknown };
    if (data.version === VERSION && Array.isArray(data.meals) && data.meals.every(isMeal)) return { meals: data.meals };
  } catch {
    // Falls through to the copy below.
  }
  // Never write over food diary entries we cannot read. Keep the original beside the new one.
  try {
    localStorage.setItem(`${KEY}-unreadable-${Date.now()}`, text);
    localStorage.removeItem(KEY);
  } catch {
    return { meals: [], trouble: 'not-saving' };
  }
  return { meals: [], trouble: 'unreadable' };
}

let state: Saved | undefined;
const listeners = new Set<() => void>();
const get = () => (state ??= read());
const tell = () => listeners.forEach((l) => l());

export function updateMeals(change: (meals: Meal[]) => Meal[]): void {
  const before = get();
  // Another tab may have saved since we last looked, so start from what is stored.
  const latest = before.trouble === 'not-saving' ? before : read();
  const meals = change(latest.meals);
  try {
    localStorage.setItem(KEY, JSON.stringify({ version: VERSION, meals }));
    state = { meals, ...(before.trouble === 'unreadable' && { trouble: before.trouble }) };
  } catch {
    state = { meals, trouble: 'not-saving' };
  }
  tell();
}

function onStorage(e: StorageEvent) {
  if (e.key !== KEY && e.key !== null) return;
  state = read();
  tell();
}

function subscribe(listener: () => void) {
  if (!listeners.size) window.addEventListener('storage', onStorage);
  listeners.add(listener);
  return () => {
    listeners.delete(listener);
    if (!listeners.size) window.removeEventListener('storage', onStorage);
  };
}

export const useMeals = () => useSyncExternalStore(subscribe, get);

/** Tests only: forget what is in memory, as a page reload would. */
export function forgetMemory() {
  state = undefined;
}
