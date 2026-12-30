import { beforeEach, describe, expect, it, vi } from 'vitest';
import { plantArt } from '../art/art';
import { cousins, PLANTS } from '../data/plants';
import { addDays, weekStart } from './days';
import type { Meal } from './meals';
import { moodOf, readMeal } from './moods';
import { parseMeal } from './parse';
import { forgetMemory, updateMeals } from './store';
import { plantsThisWeek } from './week';

const ids = (text: string) => parseMeal(text).plants.map((p) => p.id);
const meal = (over: Partial<Meal>): Meal => ({ id: Math.random().toString(), date: '2026-12-30', slot: 'lunch', plants: [], createdAt: 1, ...over });
const eat = (...list: string[]) => list.map((id) => ({ id, raw: false }));

describe('plant data', () => {
  it('has one id and one meaning for every name', () => {
    expect(new Set(PLANTS.map((p) => p.id)).size).toBe(PLANTS.length);
    const words = PLANTS.flatMap((p) => [p.name, ...p.aliases].map((w) => w.toLowerCase()));
    expect(words.filter((w, i) => words.indexOf(w) !== i)).toEqual([]);
  });
  it('is understood by its own names and plurals', () => {
    for (const p of PLANTS) for (const w of [p.name, ...p.aliases]) expect([w, ids(w)]).toEqual([w, [p.id]]);
    expect(ids('tomatoes, cherries, radishes, leeks and blueberries')).toEqual(['tomato', 'cherry', 'radish', 'leek', 'blueberry']);
  });
});

describe('stories', () => {
  const stories = PLANTS.filter((p) => p.story);
  it('each have their own drawing, sources, and a dosha label where a chart has one', () => {
    for (const p of stories) {
      expect([p.id, plantArt(p.id) === plantArt('no such plant')]).toEqual([p.id, false]);
      expect(p.story!.sources.length).toBeGreaterThan(0);
      // Arugula is on neither chart, and the app says so instead of guessing.
      if (p.id !== 'arugula') expect(p.pull).toBeDefined();
      expect(p.kind).toBeDefined();
    }
  });
  it('share one name for each plant family, so cousins can find each other', () => {
    for (const p of stories) expect(p.story!.family).toMatch(/^[a-z ]+ family$/);
    expect(cousins('carrot').map((p) => p.id)).toEqual(expect.arrayContaining(['celery', 'fennel', 'cumin', 'cilantro']));
    expect(cousins('carrot').map((p) => p.id)).not.toContain('carrot');
  });
  it('know spices by the words people cook with', () => {
    expect(ids('curry with turmeric, cumin, cloves, black pepper, jalapenos and mustard')).toEqual(['turmeric', 'cumin', 'clove', 'black-pepper', 'green-chili', 'mustard-seed']);
    expect(ids('mustard greens and sweet peppers')).toEqual(['mustard-greens', 'pepper']);
  });
});

describe('reading a typed meal', () => {
  it('guesses at a dish', () => {
    expect(parseMeal('a burrito')).toMatchObject({ dish: 'burrito', guess: true, unknown: [] });
    expect(ids('A burrito!'.replace('!', ''))).toHaveLength(6);
    expect(parseMeal('salad').plants.every((p) => p.raw)).toBe(true);
  });
  it('adds to and takes away from the guess', () => {
    expect(ids('salad with corn')).toEqual(expect.arrayContaining(['corn', 'lettuce', 'carrot']));
    expect(ids('burrito without onion or cilantro')).toEqual(['bean', 'corn', 'pepper', 'avocado']);
    expect(ids('burrito with no beans, plus okra')).not.toContain('bean');
    expect(ids('burrito with no beans, plus okra')).toContain('okra');
  });
  it('trusts a list over the guess', () => {
    expect(parseMeal('tomato cucumber salad')).toMatchObject({ guess: false, plants: [{ id: 'tomato' }, { id: 'cucumber' }] });
  });
  it('keeps long names whole', () => {
    expect(ids('sweet potato')).toEqual(['sweet-potato']);
    expect(ids('green beans and black beans')).toEqual(['green-beans', 'bean']);
    expect(ids('stir-fry of bok choy')).toEqual(['bok-choy']);
  });
  it('hears raw, cooked and the time of day', () => {
    expect(parseMeal('raw carrot and roasted beets for dinner')).toMatchObject({ slot: 'dinner', plants: [{ id: 'carrot', raw: true }, { id: 'beet', raw: false }], unknown: [] });
  });
  it('asks about words it does not know', () => {
    expect(parseMeal('a bowl of lentils, salsify and chicken').unknown).toEqual(['salsify', 'chicken']);
    expect(parseMeal('pizza')).toMatchObject({ plants: [], unknown: ['pizza'] });
    expect(parseMeal('  ')).toMatchObject({ plants: [], unknown: [] });
  });
});

describe('the week', () => {
  it('starts on Monday, across years and clock changes', () => {
    expect(weekStart('2026-12-28')).toBe('2026-12-28');
    expect(weekStart('2027-01-03')).toBe('2026-12-28');
    expect(addDays('2026-03-07', 2)).toBe('2026-03-09');
    expect(addDays('2026-10-31', 2)).toBe('2026-11-02');
  });
  it('counts each plant once, for the meal that brought it in', () => {
    const dinner = meal({ slot: 'dinner', plants: eat('corn', 'onion') });
    const lunch = meal({ slot: 'lunch', plants: eat('onion', 'kale'), createdAt: 9 });
    const old = meal({ date: '2026-12-27', plants: eat('beet') });
    const week = plantsThisWeek([dinner, lunch, old], '2026-12-30');
    expect([...week.keys()]).toEqual(['onion', 'kale', 'corn']);
    expect(week.get('onion')).toBe(lunch);
  });
});

describe('the creatures', () => {
  const words = (text: string) => readMeal(parseMeal(text).plants).values.map((v) => moodOf(v).word);
  it('react to the salad and the burrito as designed', () => {
    expect(words('salad')).toEqual(['wide awake', 'calm', 'calm']);
    expect(words('burrito')).toEqual(['restless', 'asleep', 'asleep']);
    expect(readMeal(parseMeal('salad').plants).says).toBe('Radish, tomato and carrot stir Vata, the wind. Cucumber settles it. Try something warm, oily, sour or salty with it.');
  });
  it('leave out plants no chart covers', () => {
    expect(readMeal(eat('amaranth', 'garlic')).values).toEqual(readMeal(eat('garlic')).values);
    expect(readMeal(eat('amaranth')).says).toMatch(/No dosha chart/);
  });
});

describe('saving', () => {
  beforeEach(() => { localStorage.clear(); forgetMemory(); vi.restoreAllMocks(); });
  const stored = () => JSON.parse(localStorage.getItem('veggie-explorer')!).meals as Meal[];
  it('keeps what another tab saved', () => {
    updateMeals((m) => [...m, meal({ id: 'a' })]);
    localStorage.setItem('veggie-explorer', JSON.stringify({ version: 1, meals: [...stored(), meal({ id: 'other tab' })] }));
    updateMeals((m) => [...m, meal({ id: 'b' })]);
    expect(stored().map((m) => m.id)).toEqual(['a', 'other tab', 'b']);
  });
  it('sets unreadable data aside instead of writing over it', () => {
    localStorage.setItem('veggie-explorer', '{"version":1,"meals":[{"id":7}]}');
    updateMeals((m) => [...m, meal({ id: 'new' })]);
    const copy = Object.keys(localStorage).find((k) => k.includes('unreadable'))!;
    expect(localStorage.getItem(copy)).toContain('"id":7');
    expect(stored().map((m) => m.id)).toEqual(['new']);
  });
});
