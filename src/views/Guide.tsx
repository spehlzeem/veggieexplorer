import { useMemo, useState } from 'react';
import { plantImage } from '../art/art';
import { Icon } from '../components/Icon';
import { STORIED } from '../data/plants';
import type { Kind } from '../data/types';
import { plantHref } from '../lib/hooks';
import type { Meal } from '../lib/meals';

const KINDS: { name: string; kinds: Kind[] }[] = [
  { name: 'Vegetables', kinds: ['vegetable'] },
  { name: 'Fruit', kinds: ['fruit'] },
  { name: 'Herbs and spices', kinds: ['herb', 'spice'] },
  { name: 'Grains, beans and nuts', kinds: ['grain', 'bean', 'nut'] },
];
const ALL = [...STORIED].sort((a, b) => a.name.localeCompare(b.name));

export function Guide({ week }: { week: Map<string, Meal> }) {
  const [text, setText] = useState('');
  const [kind, setKind] = useState<string>();
  const [fresh, setFresh] = useState(false);
  const shown = useMemo(() => {
    const term = text.trim().toLowerCase();
    const kinds = KINDS.find((k) => k.name === kind)?.kinds;
    return ALL.filter((p) =>
      (!kinds || (p.kind && kinds.includes(p.kind))) && (!fresh || !week.has(p.id)) &&
      (!term || [p.name, ...p.aliases, p.story!.latin, p.story!.family].some((w) => w.toLowerCase().includes(term))));
  }, [text, kind, fresh, week]);

  return (
    <main className="guide page">
      <header className="page-head">
        <div>
          <h1 tabIndex={-1}>Field guide</h1>
          <p>{ALL.length} plants, each with a story, something to try and its sources.</p>
        </div>
      </header>
      <div className="filters">
        <div className="tabs" role="group" aria-label="Kind of plant">
          <button type="button" aria-pressed={!kind} onClick={() => setKind(undefined)}>All</button>
          {KINDS.map((k) => <button key={k.name} type="button" aria-pressed={kind === k.name} onClick={() => setKind(k.name)}>{k.name}</button>)}
        </div>
        <label className="check"><input type="checkbox" checked={fresh} onChange={(e) => setFresh(e.target.checked)} /> Not eaten this week</label>
        <div className="adder-field">
          <Icon name="search" />
          <input type="search" aria-label="Search the guide" placeholder="Name or family" value={text} onChange={(e) => setText(e.target.value)} />
        </div>
      </div>
      <p className="sr" role="status">{shown.length} plants shown</p>
      {shown.length ? (
        <ul className="shelf">
          {shown.map((p) => (
            <li key={p.id}>
              <a href={plantHref(p.id)}>
                <span className="plate-art"><img src={plantImage(p.id)} alt="" loading="lazy" /></span>
                <span className="name">{p.name}</span>
                <span className="under">{week.has(p.id) ? <span className="new">Eaten this week</span> : <em>{p.story!.latin}</em>}</span>
              </a>
            </li>
          ))}
        </ul>
      ) : (
        <p className="nothing">No plant in the guide matches. <button type="button" className="link" onClick={() => { setText(''); setKind(undefined); setFresh(false); }}>Show all of them</button></p>
      )}
    </main>
  );
}
