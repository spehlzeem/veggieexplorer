import narrow from '../art/vine-week-narrow.json';
import wide from '../art/vine-week-wide.json';
import { plantImage } from '../art/art';
import { Icon } from '../components/Icon';
import { VineShape } from '../components/Vine';
import { plantById, STORIED } from '../data/plants';
import { addDays, monthDay, weekday, weekStart } from '../lib/days';
import { plantHref } from '../lib/hooks';
import type { Meal } from '../lib/meals';
import { GOAL } from '../lib/week';

interface Props {
  week: Map<string, Meal>;
  meals: Meal[];
  day: string;
  today: string;
  onDay: (day: string) => void;
}

function pace(count: number, day: string, today: string): string {
  if (count >= GOAL) return 'The vine has reached the top.';
  const left = GOAL - count;
  if (weekStart(day) !== weekStart(today)) return `${left} short of thirty.`;
  const days = 7 - Math.round((new Date(`${today}T12:00`).getTime() - new Date(`${weekStart(today)}T12:00`).getTime()) / 86_400_000);
  const each = Math.ceil(left / days);
  return `${left} to go. ${days === 1 ? 'One day left.' : `${each} new ${each === 1 ? 'plant' : 'plants'} a day would do it by Sunday.`}`;
}

export function Week({ week, meals, day, today, onDay }: Props) {
  const ids = [...week.keys()];
  const from = weekStart(day);
  const days = Array.from({ length: 7 }, (_, i) => addDays(from, i));
  const missing = STORIED.filter((p) => !week.has(p.id));
  const start = Number(from.replaceAll('-', '')) % Math.max(1, missing.length);
  const next = Array.from({ length: Math.min(6, missing.length) }, (_, i) => missing[(start + i * 11) % missing.length]!).filter((p, i, all) => all.indexOf(p) === i);
  const thisWeek = from === weekStart(today);

  return (
    <main className="week page">
      <header className="page-head">
        <div>
          <h1 tabIndex={-1}>{ids.length} of {GOAL} plants</h1>
          <p>{pace(ids.length, day, today)}</p>
        </div>
        <p className="date">
          <button type="button" className="icon-button" aria-label="Previous week" onClick={() => onDay(addDays(day, -7))}><Icon name="left" /></button>
          <span>{monthDay(from)} to {monthDay(days[6]!)}</span>
          <button type="button" className="icon-button" aria-label="Next week" disabled={thisWeek} onClick={() => { const to = addDays(day, 7); onDay(to > today ? today : to); }}><Icon name="right" /></button>
        </p>
      </header>

      <div className="week-vine">
        {([['wide', wide, 17], ['narrow', narrow, 12.5]] as const).map(([name, shape, size]) => (
          <VineShape key={name} shape={shape} grown={Math.min(ids.length, GOAL)} className={name}>
            {shape.knots.map((k, i) => {
              const id = ids[i];
              const label = <text x={k.x} y={k.y - size * 1.15} textAnchor="middle" fontSize={size}>{id ? plantById(id).name : i + 1}</text>;
              return id ? <a key={i} href={plantHref(id)}>{label}</a> : <g key={i} className="to-come" aria-hidden="true">{label}</g>;
            })}
          </VineShape>
        ))}
      </div>
      {ids.length > GOAL && <p className="beyond">And {ids.length - GOAL} more: {ids.slice(GOAL).map((id) => plantById(id).name).join(', ')}.</p>}

      <div className="week-cols">
        <section aria-labelledby="by-day">
          <h2 id="by-day">Day by day</h2>
          <table className="days">
            <tbody>
              {days.map((d) => {
                const eaten = [...new Set(meals.filter((m) => m.date === d).flatMap((m) => m.plants.map((p) => p.id)))];
                return (
                  <tr key={d} data-future={d > today || undefined}>
                    <th scope="row">{d > today ? weekday(d) : <a href="#/" onClick={() => onDay(d)}>{weekday(d)}</a>}</th>
                    <td>{eaten.length ? eaten.map((id, i) => <span key={id}>{i > 0 && ', '}<a href={plantHref(id)} className={week.get(id)?.date === d ? 'first' : ''}>{plantById(id).name}</a></span>) : d > today ? '' : 'Nothing logged'}</td>
                  </tr>
                );
              })}
            </tbody>
          </table>
          <p className="note">In bold, the first time that week.</p>
        </section>
        <section aria-labelledby="not-yet">
          <h2 id="not-yet">Not yet this week</h2>
          <ul className="shelf small">{next.map((p) => <li key={p.id}><a href={plantHref(p.id)}><span className="plate-art"><img src={plantImage(p.id)} alt="" loading="lazy" /></span><span className="name">{p.name}</span></a></li>)}</ul>
          <h2>Why thirty</h2>
          <p className="why">
            In 2018 the American Gut Project compared people who ate more than 30 kinds of plants a week with people who ate 10 or fewer. The first group had more varied gut microbes. It was a small comparison, 41 people against 44, and it shows a link, not a cause.{' '}
            <a href="https://pmc.ncbi.nlm.nih.gov/articles/PMC5954204/" target="_blank" rel="noreferrer">Read the study</a>
          </p>
        </section>
      </div>
    </main>
  );
}
