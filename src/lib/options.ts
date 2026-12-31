import { customId, plantById, PLANTS } from '../data/plants';
import type { Plant } from '../data/types';
import { weekday } from './days';
import type { MealPlant, Slot } from './meals';
import { parseMeal } from './parse';
import { list, listInside, sentenceCase } from './words';

export interface Option {
  key: string;
  kind: 'plant' | 'group' | 'custom';
  title: string;
  note: string;
  plants: MealPlant[];
  /** Plants pictured beside it. */
  pictures: string[];
  fresh?: boolean;
  dish?: string;
  guess?: boolean;
  slot?: Slot;
}
export interface OptionGroup {
  title: string;
  options: Option[];
}
export interface Offer {
  groups: OptionGroup[];
  /** Said when there is nothing to choose, or something worth knowing about the choices. */
  hint?: string;
}

interface Around {
  plate: MealPlant[];
  week: { has(id: string): boolean };
  /** Turns the seeds over each day. */
  day: string;
  recent: string[];
  last?: { day: string; plate: { plants: MealPlant[]; dish?: string } } | undefined;
}

const PREP = /^(?:raw|fresh|cooked|roasted|grilled|steamed|fried|baked|boiled|the|a|an|some)\s+/;
const natural = (p: Plant): MealPlant => ({ id: p.id, raw: !p.pull?.cooked && !!p.pull?.raw });
const names = (plants: MealPlant[]) => list(plants.map((p) => plantById(p.id).name));
const withNames = (plants: MealPlant[]) => `with ${listInside(plants.map((p) => plantById(p.id).name))}`;

function rank(plant: Plant, term: string): number {
  const name = plant.name.toLowerCase();
  if (name === term) return 0;
  if (name.startsWith(term)) return 1;
  if (name.split(' ').some((w) => w.startsWith(term))) return 2;
  if (plant.aliases.some((a) => a.toLowerCase().startsWith(term))) return 3;
  return name.includes(term) && term.length > 2 ? 4 : 9;
}

export const plantOption = (plant: Plant, before: MealPlant[], around: Around, raw?: boolean): Option => ({
  key: plant.id,
  kind: 'plant',
  title: plant.name,
  note: before.length ? withNames(before) : (plant.story?.family ?? 'story to come'),
  plants: [...before, raw === undefined ? natural(plant) : { id: plant.id, raw }],
  pictures: [plant.id],
  fresh: !around.week.has(plant.id),
});

const mix = (s: string) => [...s].reduce((h, c) => Math.imul(h ^ c.charCodeAt(0), 16777619) >>> 0, 2166136261);

/** Plants not eaten yet this week, in a new order each day. Sowing one leaves the others where they are. */
export function seeds(around: Pick<Around, 'week' | 'day'>, turn = 0, size = 6): Plant[] {
  const pool = PLANTS.filter((p) => p.story && !around.week.has(p.id))
    .map((p) => ({ p, at: mix(around.day + p.id) })).sort((a, b) => a.at - b.at).map(({ p }) => p);
  const from = pool.length > size ? (turn * size) % pool.length : 0;
  return [...pool.slice(from), ...pool.slice(0, from)].slice(0, size);
}

export function offer(query: string, around: Around): Offer {
  const onPlate = (id: string) => around.plate.some((p) => p.id === id);

  if (!query.trim()) {
    const groups: OptionGroup[] = [];
    if (around.last && !around.plate.length) {
      const { plate, day } = around.last;
      groups.push({
        title: 'Again',
        options: [{ key: 'again', kind: 'group', title: plate.dish ? sentenceCase(plate.dish) : `Same as ${weekday(day)}`, note: names(plate.plants), plants: plate.plants, pictures: plate.plants.map((p) => p.id), ...(plate.dish && { dish: plate.dish }) }],
      });
    }
    const often = around.recent.filter((id) => !onPlate(id)).slice(0, 4).map((id) => plantOption(plantById(id), [], around));
    if (often.length) groups.push({ title: 'You often eat', options: often });
    return { groups };
  }

  const parsed = parseMeal(query);
  const cut = Math.max(...[',', ';', '+', '&', ' and ', ' with '].map((sep) => { const at = query.toLowerCase().lastIndexOf(sep); return at < 0 ? -1 : at + sep.length; }));
  const tail = query.slice(Math.max(0, cut)).trim().toLowerCase().normalize('NFD').replace(/\p{M}/gu, '');
  const term = tail.replace(PREP, '');
  const before = cut > 0 ? parseMeal(query.slice(0, cut)).plants : [];
  const prep = tail !== term ? parseMeal(tail).plants[0]?.raw : undefined;

  const options: Option[] = [];
  const bundle = parsed.dish || parsed.plants.length > 1;
  if (bundle && parsed.plants.length)
    options.push({
      key: 'all', kind: 'group', plants: parsed.plants, pictures: parsed.plants.map((p) => p.id),
      title: parsed.dish ? sentenceCase(parsed.dish) : `Add all ${parsed.plants.length}`,
      note: names(parsed.plants), guess: parsed.guess,
      ...(parsed.dish && { dish: parsed.dish }), ...(parsed.slot && { slot: parsed.slot }),
    });

  const matches = term
    ? PLANTS.map((p) => ({ p, r: rank(p, term) })).filter(({ p, r }) => r < 9 && !onPlate(p.id) && !before.some((b) => b.id === p.id))
        .sort((a, b) => a.r - b.r || Number(!!b.p.story) - Number(!!a.p.story) || a.p.name.localeCompare(b.p.name)).slice(0, 7).map(({ p }) => plantOption(p, before, around, prep))
    : [];
  // While the last word is still being typed, the plant it is becoming matters more than the list so far.
  if (parsed.unknown.length && matches.length) options.unshift(...matches);
  else options.push(...matches);

  const custom: Option[] = matches.length ? [] : parsed.unknown.slice(0, 3).map((word) => ({
    key: `new-${word}`, kind: 'custom', title: `Add “${word}” as a new plant`,
    note: parsed.plants.length ? withNames(parsed.plants) : 'It counts toward thirty. Its story can come later.',
    plants: [...parsed.plants, { id: customId(word), raw: false }], pictures: [], ...(parsed.slot && { slot: parsed.slot }),
  }));

  const groups: OptionGroup[] = [];
  if (options.length) groups.push({ title: '', options });
  if (custom.length) groups.push({ title: 'Not one we know', options: custom });
  const left = parsed.notPlants.length ? `${list(parsed.notPlants.map(sentenceCase))} ${parsed.notPlants.length > 1 ? 'are not plants, so they are' : 'is not a plant, so it is'} left out.` : '';
  const already = !options.length && !custom.length && parsed.plants.length ? `${names(parsed.plants)} ${parsed.plants.length > 1 ? 'are' : 'is'} already on this plate.` : '';
  const dish = custom.length && !options.length ? 'If it is a dish, type the plants in it: tomato, basil, garlic.' : '';
  const hint = left || already || dish;
  return { groups, ...(hint && { hint }) };
}
