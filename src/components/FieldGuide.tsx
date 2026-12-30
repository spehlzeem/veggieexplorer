import { useEffect, useRef, useState } from 'react';
import { plantArt, plantImage } from '../art/art';
import { STORIED } from '../data/plants';
import type { Kind, Plant } from '../data/types';
import type { Meal, MealPlant } from '../lib/meals';
import { PlantStory } from './PlantStory';

const SHELVES: { title: string; kinds: Kind[] }[] = [
  { title: 'Vegetables', kinds: ['vegetable'] },
  { title: 'Spices and herbs', kinds: ['spice', 'herb'] },
  { title: 'Fruit', kinds: ['fruit'] },
  { title: 'Grains, beans and nuts', kinds: ['grain', 'bean', 'nut'] },
];
const shelves = SHELVES.map(({ title, kinds }) => ({
  title,
  plants: STORIED.filter((p) => p.kind && kinds.includes(p.kind)).sort((a, b) => a.name.localeCompare(b.name)),
})).filter((s) => s.plants.length);
const order: Plant[] = shelves.flatMap((s) => s.plants);

/** Every plant with a story, to read whether or not it has been on your plate. */
export function FieldGuide({ week }: { week: Map<string, Meal> }) {
  const [reading, setReading] = useState<MealPlant>();
  const dialog = useRef<HTMLDialogElement>(null);
  const page = useRef<HTMLDivElement>(null);
  const unmet = order.filter((p) => !week.has(p.id));

  const read = (id: string) => setReading({ id, raw: false });
  const turn = (by: number) => {
    const at = order.findIndex((p) => p.id === reading?.id);
    read(order[(at + by + order.length) % order.length]!.id);
  };
  const surprise = () => {
    const from = unmet.length ? unmet : order;
    read(from[Math.floor(Math.random() * from.length)]!.id);
  };

  useEffect(() => {
    if (reading && !dialog.current?.open) dialog.current?.showModal();
  }, [reading]);
  useEffect(() => {
    if (page.current) page.current.scrollTop = 0;
  }, [reading?.id]);

  return (
    <section className="guide wrap" aria-labelledby="guide-title">
      <div className="guide-head">
        <div>
          <h2 id="guide-title">Field guide</h2>
          <p>{order.length} plants to read about, eaten or not. {unmet.length ? `${unmet.length} of them have not been on your plate this week.` : 'You have eaten every one of them this week.'}</p>
        </div>
        <button type="button" className="button quiet" onClick={surprise}>Introduce me to one</button>
      </div>
      {shelves.map(({ title, plants }) => (
        <div key={title} className="shelf">
          <h3>{title}</h3>
          <ul>
            {plants.map((p) => (
              <li key={p.id}>
                <button type="button" onClick={() => read(p.id)}>
                  <span className="tile"><img src={plantImage(p.id)} alt="" loading="lazy" width="200" height="420" /></span>
                  <span>{p.name}</span>
                  {week.has(p.id) && <span className="eaten">eaten this week</span>}
                </button>
              </li>
            ))}
          </ul>
        </div>
      ))}

      <dialog ref={dialog} className="reader" aria-label="Plant story" onClose={() => setReading(undefined)}>
        {reading && (
          <>
            <div className="reader-bar">
              <button type="button" onClick={() => turn(-1)}>Previous</button>
              <button type="button" onClick={() => turn(1)}>Next plant</button>
              <button type="button" onClick={() => dialog.current?.close()}>Close</button>
            </div>
            <div className="reader-page" ref={page} tabIndex={0} role="region" aria-label="Story">
              <div className="reader-art plant" key={reading.id} aria-hidden="true" dangerouslySetInnerHTML={{ __html: plantArt(reading.id) }} />
              <PlantStory eaten={reading} week={week} onPrepare={(raw) => setReading({ ...reading, raw })} />
            </div>
          </>
        )}
      </dialog>
    </section>
  );
}
