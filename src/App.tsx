import { useEffect, useMemo, useRef, useState, type FormEvent } from 'react';
import { Bed } from './components/Bed';
import { Creature } from './components/Creature';
import { FieldGuide } from './components/FieldGuide';
import { PlantStory } from './components/PlantStory';
import { Vine } from './components/Vine';
import { customId, plantById, PLANTS } from './data/plants';
import { addDays, dayKey, longDay, weekday, weekStart } from './lib/days';
import { byTime, mealName, slotForHour, SLOTS, withPlants, type Meal, type MealPlant, type Slot } from './lib/meals';
import { DOSHAS, moodOf, readMeal } from './lib/moods';
import { parseMeal, type ParsedMeal } from './lib/parse';
import { updateMeals, useMeals } from './lib/store';
import { GOAL, plantsThisWeek } from './lib/week';
import { list, sentenceCase } from './lib/words';

/** Words we did not recognize, waiting to hear whether they are plants. */
interface Question {
  words: string[];
  mealId?: string;
  slot: Slot;
  day: string;
}

const NAMES = PLANTS.map((p) => p.name).sort((a, b) => a.localeCompare(b));

function useToday() {
  const [today, setToday] = useState(() => dayKey(new Date()));
  useEffect(() => {
    const check = () => setToday(dayKey(new Date()));
    const timer = setInterval(check, 60_000);
    document.addEventListener('visibilitychange', check);
    return () => {
      clearInterval(timer);
      document.removeEventListener('visibilitychange', check);
    };
  }, []);
  return today;
}

export function App() {
  const { meals, trouble } = useMeals();
  const today = useToday();
  const [pickedDay, setPickedDay] = useState<string>();
  const day = pickedDay ?? today;
  const [mealId, setMealId] = useState<string>();
  const [plantId, setPlantId] = useState<string>();
  const [text, setText] = useState('');
  const [extra, setExtra] = useState('');
  const [note, setNote] = useState('');
  const [question, setQuestion] = useState<Question>();
  const [undo, setUndo] = useState<{ label: string; meal: Meal }>();
  const input = useRef<HTMLInputElement>(null);

  const dayMeals = useMemo(() => meals.filter((m) => m.date === day).sort(byTime), [meals, day]);
  const meal = dayMeals.find((m) => m.id === mealId) ?? dayMeals.at(-1);
  const eaten = meal?.plants.find((p) => p.id === plantId) ?? meal?.plants.find((p) => plantById(p.id).story) ?? meal?.plants[0];
  const week = useMemo(() => plantsThisWeek(meals, day), [meals, day]);
  const reading = useMemo(() => readMeal(meal?.plants ?? []), [meal]);

  const settle = () => {
    setNote('');
    setUndo(undefined);
  };
  const goTo = (next: string) => {
    settle();
    setQuestion(undefined);
    setMealId(undefined);
    setPlantId(undefined);
    setPickedDay(next === today ? undefined : next);
  };
  const change = (id: string, edit: (m: Meal) => Meal) => updateMeals((all) => all.map((m) => (m.id === id ? edit(m) : m)));

  function create(found: Pick<ParsedMeal, 'dish' | 'guess' | 'plants'>, slot: Slot, date: string): Meal {
    const made: Meal = {
      id: crypto.randomUUID(), date, slot, plants: found.plants, createdAt: Date.now(),
      ...(found.dish && { dish: found.dish }), ...(found.guess && { guess: true }),
    };
    updateMeals((all) => [...all, made]);
    setMealId(made.id);
    setPlantId(undefined);
    return made;
  }

  function add(id: string, plants: MealPlant[]) {
    change(id, (m) => ({ ...m, plants: withPlants(m.plants, plants) }));
    if (plants[0]) setPlantId(plants[0].id);
  }

  function plantMeal(typed: string) {
    settle();
    const found = parseMeal(typed);
    const slot = found.slot ?? slotForHour(new Date().getHours());
    if (!typed.trim() || (!found.plants.length && !found.unknown.length)) {
      setQuestion(undefined);
      setNote('Type a meal first, like a salad, or the plants in it.');
      input.current?.focus();
      return;
    }
    const made = found.plants.length ? create(found, slot, day) : undefined;
    setQuestion(found.unknown.length ? { words: found.unknown, slot, day, ...(made && { mealId: made.id }) } : undefined);
    setText('');
  }

  function addExtra(e: FormEvent) {
    e.preventDefault();
    if (!meal) return;
    settle();
    const found = parseMeal(extra);
    if (found.plants.length) add(meal.id, found.plants);
    setQuestion(found.unknown.length ? { words: found.unknown, slot: meal.slot, day, mealId: meal.id } : undefined);
    setExtra('');
  }

  function answer(word: string, isPlant: boolean) {
    if (!question) return;
    let { mealId: target } = question;
    if (isPlant) {
      const plants = [{ id: customId(word), raw: false }];
      if (target && meals.some((m) => m.id === target)) add(target, plants);
      else target = create({ guess: false, plants }, question.slot, question.day).id;
    }
    const words = question.words.filter((w) => w !== word);
    setQuestion(words.length ? { ...question, words, ...(target && { mealId: target }) } : undefined);
  }

  function removeMeal(gone: Meal) {
    setNote('');
    setUndo({ label: `${sentenceCase(mealName(gone))} removed.`, meal: gone });
    updateMeals((all) => all.filter((m) => m.id !== gone.id));
    setQuestion(undefined);
    setMealId(undefined);
    input.current?.focus();
  }

  function removePlant(id: string) {
    if (!meal) return;
    if (meal.plants.length === 1) return removeMeal(meal);
    setNote('');
    setUndo({ label: `${plantById(id).name} taken out.`, meal });
    const { guess: _guess, ...rest } = meal;
    change(meal.id, () => ({ ...rest, plants: meal.plants.filter((p) => p.id !== id) }));
    setPlantId(undefined);
  }

  function putBack() {
    if (!undo) return;
    updateMeals((all) => [...all.filter((m) => m.id !== undo.meal.id), undo.meal]);
    setMealId(undo.meal.id);
    setUndo(undefined);
  }

  const fresh = meal ? meal.plants.filter((p) => week.get(p.id)?.id === meal.id) : [];
  const repeats = meal ? meal.plants.filter((p) => week.get(p.id)?.id !== meal.id) : [];
  const news = !meal
    ? week.size ? 'Nothing logged for this day.' : 'Log a meal and the first leaf opens.'
    : [
        fresh.length ? `This ${mealName(meal)} grew the vine by ${fresh.length} ${fresh.length === 1 ? 'knot' : 'knots'}.` : `Nothing new to the vine in this ${mealName(meal)}.`,
        fresh.length && repeats.length ? `${list(repeats.map((p) => plantById(p.id).name))} already counted this week.` : '',
      ].filter(Boolean).join(' ');
  const when = day === today ? '' : day === addDays(today, -1) ? ' yesterday' : ` on ${weekday(day)}`;
  const suggestions = PLANTS.filter((p) => p.story && !week.has(p.id) && !meal?.plants.some((m) => m.id === p.id)).slice(0, 14);

  return (
    <>
      <header className="top"><span className="wordmark">Veggie Explorer</span></header>
      <main>
        <Vine grown={Math.min(week.size, GOAL)} />

        {trouble && (
          <p className="trouble wrap" role="alert">
            {trouble === 'not-saving'
              ? 'This browser is not letting me save, so today’s meals will be gone when you close the page. Check that private browsing is off and there is free space.'
              : 'I could not read your earlier meals. I kept a copy of them in this browser and started a fresh page.'}
          </p>
        )}

        <section className="wrap log">
          <div className="log-form">
            <h1>What did you eat{when}?</h1>
            <form onSubmit={(e) => { e.preventDefault(); plantMeal(text); }}>
              <label htmlFor="meal">Say it plainly. A meal, or the plants in it.</label>
              <div className="field">
                <input id="meal" ref={input} type="text" autoComplete="off" placeholder="a burrito" value={text} onChange={(e) => { setText(e.target.value); setNote(''); }} />
                <button type="submit" className="button">Plant it</button>
              </div>
            </form>

            {question && (
              <div className="question" role="group" aria-label="Words I do not know">
                {question.words.map((word) => (
                  <div key={word}>
                    <p>I do not know <strong>{word}</strong>. Is it a plant?</p>
                    <button type="button" onClick={() => answer(word, true)} aria-label={`Yes, plant ${word}`}>Yes, plant it</button>
                    <button type="button" onClick={() => answer(word, false)} aria-label={`No, leave out ${word}`}>No</button>
                  </div>
                ))}
                {!question.mealId && <p className="hint">If it is a dish, name the plants in it, like tomato, basil and garlic.</p>}
              </div>
            )}

            <div className="day">
              <button type="button" className="arrow" aria-label="Day before" onClick={() => goTo(addDays(day, -1))}><Arrow left /></button>
              <span>{day === today ? 'Today, ' : ''}{longDay(day)}</span>
              <button type="button" className="arrow" aria-label="Day after" disabled={day >= today} onClick={() => goTo(addDays(day, 1))}><Arrow /></button>
            </div>
            <div className="chips">
              {dayMeals.map((m) => (
                <button key={m.id} type="button" aria-pressed={m.id === meal?.id} onClick={() => { settle(); setMealId(m.id); setPlantId(undefined); }}>
                  {sentenceCase(m.slot)}{m.dish ? `: ${m.dish}` : ''}
                </button>
              ))}
              {!dayMeals.length && ['a salad', 'a burrito'].map((t) => (
                <button key={t} type="button" onClick={() => plantMeal(t)}>Try {t}</button>
              ))}
            </div>

            <div className="count" aria-live="polite">
              <p className="tally">{week.size} of {GOAL} plants {weekStart(day) === weekStart(today) ? 'this week' : 'that week'}</p>
              <p>{note || news}{week.size >= GOAL && !note ? ' The vine has reached the top.' : ''}</p>
            </div>
            {undo && <p className="undo" role="status">{undo.label} <button type="button" onClick={putBack}>Undo</button></p>}
          </div>

          <div className="creatures">
            <ul>
              {DOSHAS.map((d, i) => {
                const { mood, word } = moodOf(reading.values[i] ?? 0);
                return (
                  <li key={d.id}>
                    <Creature dosha={d.id} mood={mood} />
                    <strong>{d.name}</strong>
                    <span className="element">{d.element}</span>
                    <span className="mood">{word}</span>
                  </li>
                );
              })}
            </ul>
            <p className="says" aria-live="polite">{reading.says}</p>
          </div>
        </section>

        <section className="ground" aria-label="Your meal as living plants">
          <div className="wrap ground-head">
            <div>
              <h2>{meal ? `Your ${mealName(meal)}, before it was ${meal.dish ? 'a ' : ''}${mealName(meal)}` : 'An empty bed, ready for planting'}</h2>
              {meal?.guess && <p>This is my guess at a {meal.dish}. Take out anything that was not in yours.</p>}
            </div>
            {meal && (
              <div className="meal-tools">
                <label>Eaten at <select value={meal.slot} onChange={(e) => change(meal.id, (m) => ({ ...m, slot: e.target.value as Slot }))}>
                  {SLOTS.map((s) => <option key={s} value={s}>{s}</option>)}
                </select></label>
                <button type="button" onClick={() => removeMeal(meal)}>Delete meal</button>
              </div>
            )}
          </div>
          <Bed key={meal?.id ?? 'empty'} plants={meal?.plants ?? []} chosen={eaten?.id} onChoose={(id) => { settle(); setPlantId(id); }} />
          {meal && eaten && (
            <div className="underground">
              <PlantStory
                eaten={eaten}
                week={week}
                onPrepare={(raw) => change(meal.id, (m) => ({ ...m, plants: m.plants.map((p) => (p.id === eaten.id ? { ...p, raw } : p)) }))}
                onRemove={() => removePlant(eaten.id)}
              />
            </div>
          )}
        </section>

        {meal && (
          <section className="wrap more">
            <h2>Anything else in it?</h2>
            <form onSubmit={addExtra}>
              <label htmlFor="extra">Another plant in this {mealName(meal)}</label>
              <div className="field">
                <input id="extra" type="text" autoComplete="off" list="plant-names" value={extra} onChange={(e) => setExtra(e.target.value)} />
                <button type="submit" className="button quiet">Add it</button>
              </div>
              <datalist id="plant-names">{NAMES.map((n) => <option key={n} value={n} />)}</datalist>
            </form>
            {!!suggestions.length && (
              <div className="chips">
                {suggestions.map((p) => (
                  <button key={p.id} type="button" onClick={() => { settle(); add(meal.id, [{ id: p.id, raw: meal.dish === 'salad' }]); }}>{p.name}</button>
                ))}
              </div>
            )}
          </section>
        )}
        <FieldGuide week={week} />
      </main>
      <footer className="wrap">
        <p>Dosha and Chinese medicine notes describe traditions, and lists disagree. The creatures are for learning about food, not for diagnosing or treating illness. Your meals are saved only in this browser.</p>
      </footer>
    </>
  );
}

function Arrow({ left = false }: { left?: boolean }) {
  return (
    <svg width="20" height="20" viewBox="0 0 20 20" aria-hidden="true" style={left ? { transform: 'scaleX(-1)' } : undefined}>
      <path d="M7 4 L13 10 L7 16" fill="none" stroke="currentColor" strokeWidth="2.2" strokeLinecap="round" strokeLinejoin="round" />
    </svg>
  );
}
