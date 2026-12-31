import { beforeEach, describe, expect, it, vi } from 'vitest';
import { plantImage } from '../art/art';
import { cousins, PLANTS } from '../data/plants';
import { RECIPES } from '../data/recipes';
import { addDays, weekStart } from './days';
import type { Meal } from './meals';
import { readMeal } from './moods';
import { offer, seeds } from './options';
import { parseMeal } from './parse';
import { addTo, clearSlot, lastTime, moveSlot, plateAt, removeFrom } from './plate';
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
      expect([p.id, plantImage(p.id) === plantImage('no such plant')]).toEqual([p.id, false]);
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
  it('knows every plant in every dish, by all its names', () => {
    const known = new Set(PLANTS.map((p) => p.id));
    for (const r of RECIPES) {
      expect([r.name, r.plants.filter((p) => !known.has(p.id))]).toEqual([r.name, []]);
      for (const name of [r.name, ...(r.also ?? [])]) expect([name, parseMeal(name).dish]).toEqual([name, r.name]);
    }
    expect(ids('fruit salad')).not.toContain('lettuce');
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
    expect(parseMeal('a bowl of lentils, salsify and chicken')).toMatchObject({ unknown: ['salsify'], notPlants: ['chicken'] });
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
  const read = (text: string) => readMeal(parseMeal(text).plants);
  it('tell meals apart instead of averaging everything to calm', () => {
    expect(read('salad').moods).not.toEqual(read('burrito').moods);
    expect(new Set(RECIPES.map((r) => readMeal(r.plants).moods.join())).size).toBeGreaterThan(8);
  });
  it('name the plants that do the stirring', () => {
    expect(read('burrito').says).toBe('Black bean, corn and sweet pepper stir vata. Cilantro and avocado settle it. Something warm, oily, sour or salty would steady it.');
  });
  it('leave out plants no chart covers', () => {
    expect(readMeal(eat('amaranth', 'garlic')).moods).toEqual(readMeal(eat('garlic')).moods);
    expect(readMeal(eat('amaranth')).says).toMatch(/No dosha chart/);
  });
});

describe('adding', () => {
  const around = { plate: [], week: new Map(), day: '2026-12-30', recent: [] };
  const titles = (text: string) => offer(text, around).groups.flatMap((g) => g.options.map((o) => o.title));
  it('finds plants from their first letters, by any name', () => {
    expect(titles('carr')[0]).toBe('Carrot');
    expect(titles('aubergine')[0]).toBe('Eggplant');
  });
  it('keeps what was already typed when the last word is still being written', () => {
    const [first] = offer('rice, brocc', around).groups[0]!.options;
    expect(first).toMatchObject({ title: 'Broccoli', note: 'with rice' });
    expect(first!.plants.map((p) => p.id)).toEqual(['rice', 'broccoli']);
  });
  it('offers a whole dish or a whole list at once', () => {
    expect(titles('burrito')[0]).toBe('Burrito');
    expect(titles('kale, rice and garlic')[0]).toBe('Add all 3');
  });
  it('leaves out what is not a plant, and says so', () => {
    expect(offer('kale and chicken', around)).toMatchObject({ hint: 'Chicken is not a plant, so it is left out.' });
  });
  it('offers a word it does not know as a new plant', () => {
    expect(titles('salsify')).toEqual(['Add “salsify” as a new plant']);
  });
  it('offers seeds you have not eaten, and never the same handful twice in a row', () => {
    const first = seeds(around).map((p) => p.id);
    expect(first).toHaveLength(6);
    expect(seeds({ ...around, week: new Map([[first[0]!, meal({})]]) }).map((p) => p.id)).not.toContain(first[0]);
    expect(seeds(around, 1).some((p) => first.includes(p.id))).toBe(false);
  });
});

describe('one plate for each sitting', () => {
  const day = '2026-12-30';
  it('joins meals logged at the same sitting, without repeats', () => {
    const all = [meal({ plants: eat('onion', 'kale') }), meal({ plants: eat('kale', 'corn'), createdAt: 2 })];
    expect(plateAt(all, day, 'lunch').plants.map((p) => p.id)).toEqual(['onion', 'kale', 'corn']);
    expect(plateAt(removeFrom(all, day, 'lunch', 'kale'), day, 'lunch').plants.map((p) => p.id)).toEqual(['onion', 'corn']);
  });
  it('adds, moves and clears without touching other meals', () => {
    const other = meal({ slot: 'dinner', plants: eat('beet') });
    const all = addTo(addTo([other], day, 'lunch', eat('kale')), day, 'lunch', eat('kale', 'corn'));
    expect(plateAt(all, day, 'lunch').plants).toEqual(eat('kale', 'corn'));
    expect(clearSlot(all, day, 'lunch')).toEqual([other]);
    expect(plateAt(moveSlot(all, day, 'lunch', 'dinner'), day, 'dinner').plants).toHaveLength(3);
  });
  it('drops a meal when its last plant goes', () => {
    expect(removeFrom([meal({ plants: eat('kale') })], day, 'lunch', 'kale')).toEqual([]);
  });
  it('remembers the last time you ate at this sitting', () => {
    const old = [meal({ date: '2026-12-28', plants: eat('kale') }), meal({ date: '2026-12-29', slot: 'dinner', plants: eat('corn') })];
    expect(lastTime(old, day, 'lunch')).toMatchObject({ day: '2026-12-28', plate: { plants: eat('kale') } });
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
