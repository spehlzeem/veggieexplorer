import { useEffect, useState } from 'react';
import { plantImage, usePlantArt } from '../art/art';
import { Icon } from '../components/Icon';
import { PlantStory } from '../components/PlantStory';
import { plantById, STORIED } from '../data/plants';
import { plantHref } from '../lib/hooks';
import type { Slot } from '../lib/meals';
import { changesWithHeat } from '../lib/moods';
import { addTo, plateAt } from '../lib/plate';
import type { DayProps } from './Today';

const ORDER = [...STORIED].sort((a, b) => a.name.localeCompare(b.name));

type Props = Pick<DayProps, 'meals' | 'week' | 'today' | 'act'> & { id: string; slot: Slot };

/** A whole page for one plant: its portrait, roots and all, beside its story. */
export default function PlantPage({ id, meals, week, today, slot, act }: Props) {
  const plant = plantById(id);
  const art = usePlantArt(id);
  const [raw, setRaw] = useState(!plant.pull?.cooked && !!plant.pull?.raw);
  const at = ORDER.findIndex((p) => p.id === id);
  const before = ORDER[(at - 1 + ORDER.length) % ORDER.length]!;
  const after = ORDER[(at + 1) % ORDER.length]!;
  const eaten = plateAt(meals, today, slot).plants.some((p) => p.id === id);

  useEffect(() => {
    const turn = (e: KeyboardEvent) => {
      if (e.altKey || e.metaKey || e.ctrlKey || (e.target as HTMLElement).closest('input, select, textarea')) return;
      if (e.key === 'ArrowLeft') window.location.hash = plantHref(before.id);
      if (e.key === 'ArrowRight') window.location.hash = plantHref(after.id);
    };
    window.addEventListener('keydown', turn);
    return () => window.removeEventListener('keydown', turn);
  }, [before.id, after.id]);

  return (
    <main className="plant-page">
      <div className="portrait">
        {art ? <span className="living" data-drawn="" key={id} dangerouslySetInnerHTML={{ __html: art }} /> : <img src={plantImage(id)} alt="" />}
      </div>
      <div className="plant-words">
        <nav className="turn" aria-label="Field guide pages">
          <a href="#/guide">Field guide</a>
          {at >= 0 && <span><a href={plantHref(before.id)}><Icon name="left" /> {before.name}</a><a href={plantHref(after.id)}>{after.name} <Icon name="right" /></a></span>}
        </nav>
        <PlantStory id={id} raw={raw} week={week} heading="h1">
          <div className="plant-actions">
            <button type="button" className="button" disabled={eaten} onClick={() => act(`${plant.name} added to today’s ${slot}.`, (all) => addTo(all, today, slot, [{ id, raw }]))}>{eaten ? `In today’s ${slot}` : `Add to today’s ${slot}`}</button>
            {changesWithHeat(plant) && (
              <div className="tabs" role="group" aria-label="How it is prepared">
                <button type="button" aria-pressed={!raw} onClick={() => setRaw(false)}>Cooked</button>
                <button type="button" aria-pressed={raw} onClick={() => setRaw(true)}>Raw</button>
              </div>
            )}
          </div>
        </PlantStory>
      </div>
    </main>
  );
}
