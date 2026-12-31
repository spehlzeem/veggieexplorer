import { useMemo, useRef, useState } from 'react';
import { Adder } from '../components/Adder';
import { Garden } from '../components/Garden';
import { Icon } from '../components/Icon';
import { PlantStory } from '../components/PlantStory';
import { PlateTable } from '../components/PlateTable';
import { FrameTop } from '../components/Vine';
import { plantById } from '../data/plants';
import { addDays, monthDay, shortDay, weekday } from '../lib/days';
import { useWide } from '../lib/hooks';
import { SLOTS, type Meal, type Slot } from '../lib/meals';
import { DOSHAS, pullOf, readMeal, signs, type DoshaId } from '../lib/moods';
import { plantOption, seeds, type Option } from '../lib/options';
import { addTo, clearSlot, lastTime, moveSlot, plateAt, prepareIn, removeFrom } from '../lib/plate';
import { GOAL } from '../lib/week';
import { sentenceCase } from '../lib/words';

export interface DayProps {
  meals: Meal[];
  week: Map<string, Meal>;
  day: string;
  today: string;
  slot: Slot;
  onDay: (day: string) => void;
  onSlot: (slot: Slot) => void;
  /** Changes the diary, and remembers how to undo it. */
  act: (label: string, change: (all: Meal[]) => Meal[]) => void;
}

export function Today({ meals, week, day, today, slot, onDay, onSlot, act }: DayProps) {
  const [picked, setPicked] = useState<string>();
  const [greet, setGreet] = useState<Record<DoshaId, number>>({ vata: 0, pitta: 0, kapha: 0 });
  const [turn, setTurn] = useState(0);
  const input = useRef<HTMLInputElement>(null);
  const roomy = useWide(761);

  const plate = useMemo(() => plateAt(meals, day, slot), [meals, day, slot]);
  const reading = useMemo(() => readMeal(plate.plants), [plate]);
  const chosen = plate.plants.find((p) => p.id === picked) ?? plate.plants.find((p) => plantById(p.id).story) ?? plate.plants[0];
  const around = useMemo(() => {
    const times = new Map<string, number>();
    for (const m of meals) for (const p of m.plants) times.set(p.id, (times.get(p.id) ?? 0) + 1);
    const recent = [...times].filter(([, n]) => n > 1).sort((a, b) => b[1] - a[1]).map(([id]) => id);
    return { plate: plate.plants, week, day, recent, last: lastTime(meals, day, slot) };
  }, [meals, plate, week, day, slot]);

  function add(option: Option) {
    const to = option.slot ?? slot;
    const landed = option.plants.filter((p) => !plateAt(meals, day, to).plants.some((o) => o.id === p.id));
    act(`${landed.length === 1 ? plantById(landed[0]!.id).name : `${landed.length} plants`} added to ${to}.`, (all) => addTo(all, day, to, option.plants, option.dish, option.guess));
    if (to !== slot) onSlot(to);
    setPicked((landed.find((p) => plantById(p.id).story) ?? landed[0])?.id);
    // Each creature answers the plants that stir it, once they are up.
    const stirred = DOSHAS.filter((_, i) => landed.some((p) => { const pull = pullOf(plantById(p.id), p.raw); return pull && signs(pull)[i] === 1; }));
    setTimeout(() => setGreet((g) => ({ ...g, ...Object.fromEntries(stirred.map((d) => [d.id, g[d.id] + 1])) })), 900);
  }

  const name = plate.dish ?? slot;
  const isToday = day === today;
  const grown = Math.min(week.size, GOAL);
  const remove = (id: string, from = slot) => act(`${plantById(id).name} removed.`, (all) => removeFrom(all, day, from, id));
  return (
    <main className="today">
      <FrameTop grown={grown} />
      <section className="composer" aria-label="Log a meal">
        <p className="date">
          <button type="button" className="icon-button" aria-label="Previous day" onClick={() => onDay(addDays(day, -1))}><Icon name="left" /></button>
          <span className="long">{weekday(day)}, {monthDay(day)}</span><span className="short">{shortDay(day)}</span>
          <button type="button" className="icon-button" aria-label="Next day" disabled={isToday} onClick={() => onDay(addDays(day, 1))}><Icon name="right" /></button>
          {!isToday && <button type="button" className="link" onClick={() => onDay(today)}>Back to today</button>}
        </p>
        <h1 tabIndex={-1}>What did you <em>eat?</em></h1>
        <div className="tabs" role="group" aria-label="Meal">
          {SLOTS.map((s) => {
            const n = plateAt(meals, day, s).plants.length;
            return <button key={s} type="button" aria-pressed={s === slot} onClick={() => { onSlot(s); setPicked(undefined); }}>{sentenceCase(s)}{n > 0 && <span className="n"> {n}<span className="sr"> plants</span></span>}</button>;
          })}
        </div>
        <Adder
          label={`Add to ${isToday ? '' : `${weekday(day)} `}${slot}`} around={around} slot={slot} roomy={roomy} onAdd={add} inputRef={input}
          plateFor={(target) => plateAt(meals, day, target).plants}
          garden={({ matches, preview, slot: target }) => (
            <>
              <p className="grow-note">{preview || matches ? '' : !week.size ? 'Nothing is growing yet. Log a plant and this page starts to grow.' : week.size >= GOAL ? `${week.size} plants. The whole page has grown.` : ''}</p>
              <Garden
                plants={plate.plants} chosen={chosen?.id} onChoose={setPicked} reading={reading} greet={greet} grown={grown} week={[...week.keys()]} slot={target}
                matches={matches} preview={roomy ? preview : undefined} eaten={(id) => plateAt(meals, day, target).plants.some((p) => p.id === id)}
                onToggle={(p) => (plateAt(meals, day, target).plants.some((o) => o.id === p.id) ? remove(p.id, target) : add({ ...plantOption(plantById(p.id), [], around, p.raw), slot: target }))}
                seeds={seeds({ week, day }, turn)} onSow={(p) => add(plantOption(p, [], around))} onMoreSeeds={() => setTurn(turn + 1)}
              />
            </>
          )}
        />
      </section>

      {chosen && (
        <div className="ground">
          <section className="meal" aria-labelledby="meal-name">
            <h2 id="meal-name" tabIndex={-1}>{plate.dish ? `Your ${name}, before it was a ${name}` : `Your ${name}, before it was ${name}`}</h2>
            <p className="says" aria-live="polite">{reading.says}</p>
            <PlateTable
              plants={plate.plants} chosen={chosen.id} onChoose={setPicked}
              isNew={(id) => { const first = week.get(id); return first?.date === day && first.slot === slot; }}
              onPrepare={(id, raw) => act(`${plantById(id).name} is now ${raw ? 'raw' : 'cooked'}.`, (all) => prepareIn(all, day, slot, id, raw))}
              onRemove={(id) => { remove(id); input.current?.focus(); }}
            />
            <p className="key"><span><i className="dot full" /> stirs</span><span><i className="dot" /> settles</span><span><i className="dash" /> mild</span></p>
            {plate.guess && <p className="note">This is a typical {name}. Remove what was not in yours.</p>}
            <div className="meal-tools">
              <label>Move to <select value={slot} onChange={(e) => { const to = e.target.value as Slot; act(`Moved to ${to}.`, (all) => moveSlot(all, day, slot, to)); onSlot(to); }}>{SLOTS.map((s) => <option key={s} value={s}>{s}</option>)}</select></label>
              <button type="button" className="link" onClick={() => { act(`${sentenceCase(slot)} cleared.`, (all) => clearSlot(all, day, slot)); input.current?.focus(); }}>Clear {slot}</button>
            </div>
          </section>
          <PlantStory id={chosen.id} raw={chosen.raw} week={week} heading="h2" />
        </div>
      )}
    </main>
  );
}
