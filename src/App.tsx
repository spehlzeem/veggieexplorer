import { useEffect, useMemo, useRef, useState } from 'react';
import { Icon, Mark } from './components/Icon';
import { Vine } from './components/Vine';
import { plantById } from './data/plants';
import { useRoute, useToday } from './lib/hooks';
import { byTime, slotForHour, type Meal, type Slot } from './lib/meals';
import { updateMeals, useMeals } from './lib/store';
import { GOAL, plantsThisWeek } from './lib/week';
import { Guide } from './views/Guide';
import PlantPage from './views/PlantPage';
import { Today } from './views/Today';
import { Week } from './views/Week';

const PAGES = [['today', '#/', 'Today'], ['week', '#/week', 'This week'], ['guide', '#/guide', 'Field guide']] as const;

/** A change that can be taken back: the days it touched, as they were. */
interface Change {
  label: string;
  dates: string[];
  before: Meal[];
}

export function App() {
  const { meals, trouble } = useMeals();
  const today = useToday();
  const route = useRoute();
  const [pickedDay, setPickedDay] = useState<string>();
  const [pickedSlot, setPickedSlot] = useState<Slot>();
  const [changes, setChanges] = useState<Change[]>([]);
  const day = pickedDay ?? today;
  const lastMeal = meals.filter((m) => m.date === day).sort(byTime).at(-1);
  // Open where the day left off, and otherwise at the meal it is time for.
  const slot = pickedSlot ?? lastMeal?.slot ?? slotForHour(new Date().getHours());
  const week = useMemo(() => plantsThisWeek(meals, day), [meals, day]);
  const plant = route.page === 'plant' ? route.id : '';

  const onDay = (next: string) => {
    setPickedDay(next === today ? undefined : next);
    setPickedSlot(undefined);
    setChanges([]);
  };
  const act = (label: string, change: (all: Meal[]) => Meal[]) => {
    const date = route.page === 'plant' ? today : day;
    setPickedSlot(slot);
    setChanges((all) => [...all.slice(-19), { label, dates: [date], before: meals.filter((m) => m.date === date) }]);
    updateMeals(change);
  };
  const undo = () => {
    const last = changes.at(-1);
    if (!last) return;
    updateMeals((all) => [...all.filter((m) => !last.dates.includes(m.date)), ...last.before]);
    setChanges(changes.slice(0, -1));
  };

  // A new page starts at its top, with focus on its title.
  const arrived = useRef(false);
  useEffect(() => {
    document.title = `${plant ? plantById(plant).name : PAGES.find(([p]) => p === route.page)![2]} · Veggie Explorer`;
    if (!arrived.current) {
      arrived.current = true;
      return;
    }
    window.scrollTo?.(0, 0);
    document.querySelector<HTMLElement>('main h1')?.focus({ preventScroll: true });
  }, [route.page, plant]);

  // The undo bar belongs to the page the change was made on, and steps aside after a while.
  useEffect(() => setChanges([]), [route.page, plant]);
  useEffect(() => {
    if (!changes.length) return;
    const done = setTimeout(() => setChanges([]), 20_000);
    return () => clearTimeout(done);
  }, [changes]);

  const last = changes.at(-1);
  // The page is as grown as the week is: this feeds the color that arrives with each plant.
  const growth = Math.min(week.size / GOAL, 1);
  useEffect(() => document.documentElement.style.setProperty('--growth', String(growth)), [growth]);
  const shared = { meals, week, day, today, slot, onDay, onSlot: setPickedSlot, act };
  return (
    <>
      <a className="skip" href="#main" onClick={(e) => { e.preventDefault(); document.querySelector<HTMLElement>('main h1')?.focus(); }}>Skip to content</a>
      <header className="top">
        <a className="wordmark" href="#/"><Mark growth={growth} />Veggie Explorer</a>
        <nav aria-label="Pages">
          {PAGES.map(([page, href, name]) => <a key={page} href={href} aria-current={route.page === page || (page === 'guide' && plant) ? 'page' : undefined}>{name}</a>)}
        </nav>
        <a className="tally" href="#/week"><strong>{week.size}</strong> of {GOAL} plants</a>
      </header>
      {trouble && (
        <p className="trouble" role="alert">
          {trouble === 'not-saving'
            ? 'This browser is not letting us save. Today’s meals will be gone when you close the page. Check that private browsing is off and there is free space.'
            : 'Your earlier meals could not be read. A copy is kept in this browser, and this is a fresh start.'}
        </p>
      )}
      {(route.page === 'guide' || plant) && <Vine grown={Math.min(week.size, GOAL)} />}
      {route.page === 'today' && <Today {...shared} />}
      {route.page === 'week' && <Week {...shared} />}
      {route.page === 'guide' && <Guide week={week} />}
      {route.page === 'plant' && <PlantPage key={route.id} id={route.id} {...shared} week={week} />}
      <footer className="foot">
        <p>Dosha and Chinese medicine notes describe traditions, and their lists disagree. They are for learning about food, not for diagnosing or treating illness. Your meals are saved only in this browser.</p>
      </footer>
      <div className="toast" role="status">
        {last && (
          <>
            <span>{last.label}</span>
            <button type="button" onClick={undo}>Undo</button>
            <button type="button" className="icon-button" aria-label="Dismiss" onClick={() => setChanges([])}><Icon name="close" /></button>
          </>
        )}
      </div>
    </>
  );
}
