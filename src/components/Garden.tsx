import { memo, useEffect, useRef, useState, type ReactNode } from 'react';
import { plantImage, soil, usePlantArt } from '../art/art';
import { plantById } from '../data/plants';
import type { Plant } from '../data/types';
import { useStillOffscreen } from '../lib/hooks';
import type { MealPlant } from '../lib/meals';
import { DOSHAS, MOOD_WORD, type DoshaId, type Reading } from '../lib/moods';
import type { Option } from '../lib/options';
import { Creature } from './Creature';
import { Icon, Seed } from './Icon';
import { FrameSides } from './Vine';

function Living({ id, order, up = false }: { id: string; order: number; up?: boolean }) {
  const art = usePlantArt(id);
  const [wasUp] = useState(up);
  return <span className="living" data-drawn={art ? '' : undefined} data-up={wasUp || undefined} style={{ '--order': Math.min(order, 9) } as React.CSSProperties} dangerouslySetInnerHTML={{ __html: art ?? '' }} />;
}

/** Everything else eaten this week, farther off. Each keeps its place as others come up around it. */
const Meadow = memo(function Meadow({ ids }: { ids: string }) {
  return (
    <div className="meadow" aria-hidden="true">
      {ids.split(' ').filter(Boolean).map((id) => {
        const [plant = '', n = '0'] = id.split(':');
        const i = Number(n);
        const at = (0.31 + i * 0.618034) % 1;
        return <img key={plant} src={plantImage(plant)} alt="" style={{ left: `${3 + at * 94}%`, '--tall': 0.72 + ((i * 7) % 10) / 22 } as React.CSSProperties} />;
      })}
    </div>
  );
});

export interface Matches {
  options: Option[];
  selected: number;
  listId: string;
  onPoint: (at: number) => void;
  onPick: (option: Option) => void;
}

interface Props {
  plants: MealPlant[];
  chosen?: string | undefined;
  onChoose: (id: string) => void;
  /** Every plant this week, in the order it came up. */
  week: string[];
  grown: number;
  reading: Reading;
  /** Counts up for each creature every time a plant that moves it goes in. */
  greet: Record<DoshaId, number>;
  slot: string;
  /** Search results stand in the garden while you type. */
  matches?: Matches | undefined;
  /** So do a dish's plants, each of which can go in on its own. */
  preview?: Option | undefined;
  eaten: (id: string) => boolean;
  onToggle: (plant: MealPlant) => void;
  seeds: Plant[];
  onSow: (plant: Plant) => void;
  onMoreSeeds: () => void;
}

export function Garden({ plants, chosen, onChoose, week, grown, reading, greet, slot, matches, preview, eaten, onToggle, seeds, onSow, onMoreSeeds }: Props) {
  const scene = useRef<HTMLElement>(null);
  const row = useRef<HTMLElement>(null);
  const [asked, setAsked] = useState<DoshaId>();
  const [hello, setHello] = useState<Record<string, number>>({});
  useStillOffscreen(scene);
  const picking = !!matches || !!preview;
  // Plants already standing do not come up again when a search ends.
  const up = useRef(new Set<string>());
  useEffect(() => {
    if (!picking) up.current = new Set(plants.map((p) => p.id));
  }, [plants, picking]);
  const at = matches ? matches.options[matches.selected]?.key : preview ? undefined : chosen;

  // Bring the plant in question into view without moving the page.
  useEffect(() => {
    const box = row.current;
    const here = box?.querySelector<HTMLElement>('[data-here]');
    if (!here || !box) return;
    const left = here.offsetLeft - (box.clientWidth - here.offsetWidth) / 2;
    if (here.offsetLeft < box.scrollLeft || here.offsetLeft + here.offsetWidth > box.scrollLeft + box.clientWidth) box.scrollTo?.({ left, behavior: 'smooth' });
  }, [at]);

  const inFront = new Set(picking ? [] : plants.map((p) => p.id));
  const meadow = week.map((id, i) => `${id}:${i}`).filter((_, i) => !inFront.has(week[i]!)).join(' ');
  const about = DOSHAS.find((d) => d.id === asked);
  const stand = (id: string, i: number, name: ReactNode) => <><Living id={id} order={picking ? 0 : i} up={!picking && up.current.has(id)} /><span className="plant-name">{name}</span></>;

  return (
    <section className="garden" ref={scene} aria-label="Your garden this week">
      <FrameSides grown={grown} />
      <Meadow ids={picking ? '' : meadow} />
      <div className="soil" aria-hidden="true" dangerouslySetInnerHTML={{ __html: soil }} />
      <div className="scene" data-picking={picking || undefined}>
        {matches ? (
          <div className="row" ref={(el) => { row.current = el; }} role="listbox" id={matches.listId} aria-label="Matching plants">
            {matches.options.map((o, i) => (
              <div
                key={o.key} className="stand" id={`${matches.listId}-${i}`} role="option" aria-selected={i === matches.selected} aria-label={`${o.title}, ${o.note}`} data-here={i === matches.selected || undefined}
                onPointerDown={(e) => e.preventDefault()} onPointerMove={(e) => { if (e.pointerType === 'mouse' && i !== matches.selected) matches.onPoint(i); }} onClick={() => matches.onPick(o)}
              >{stand(o.key, i, <><Icon name="plus" />{o.title}</>)}</div>
            ))}
          </div>
        ) : preview ? (
          <div className="row" ref={(el) => { row.current = el; }} role="group" aria-label={`Plants in ${preview.dish ?? 'your list'}`}>
            {preview.plants.map((p, i) => {
              const { name } = plantById(p.id);
              return (
                <button key={p.id} type="button" className="stand" aria-pressed={eaten(p.id)} aria-label={eaten(p.id) ? `Take ${name} out of ${slot}` : `Add ${name} to ${slot}`} onClick={() => onToggle(p)}>
                  {stand(p.id, i, <><Icon name={eaten(p.id) ? 'check' : 'plus'} />{name}</>)}
                </button>
              );
            })}
          </div>
        ) : plants.length > 0 ? (
          <>
            <ul className="row" ref={(el) => { row.current = el; }} aria-label="Plants in this meal">
              {plants.map(({ id }, i) => (
                <li key={id}>
                  <button type="button" className="stand" aria-pressed={id === chosen} data-here={id === chosen || undefined} onClick={() => onChoose(id)}>{stand(id, i, plantById(id).name)}</button>
                </li>
              ))}
            </ul>
            <ul className="company" aria-label="The three doshas">
              {DOSHAS.map((d, i) => (
                <li key={d.id}>
                  <button
                    type="button" aria-expanded={asked === d.id} aria-controls="about-dosha"
                    onClick={() => { setAsked(asked === d.id ? undefined : d.id); setHello((h) => ({ ...h, [d.id]: (h[d.id] ?? 0) + 1 })); }}
                  >
                    <Creature dosha={d.id} mood={reading.moods[i] ?? 'calm'} greet={greet[d.id] + (hello[d.id] ?? 0)} />
                    <span className="dosha">{d.name}</span>
                    <span className="mood">{MOOD_WORD[reading.moods[i] ?? 'calm']}</span>
                  </button>
                </li>
              ))}
            </ul>
          </>
        ) : <div className="bare" />}
      </div>
      <div className="about" id="about-dosha" aria-live="polite">
        {about && plants.length > 0 && !picking && (
          <p>
            <strong>{about.name}, {about.element}.</strong> {about.about} The idea comes from Ayurveda, a traditional medicine of India. It is a way of looking at food, not medical advice.
          </p>
        )}
      </div>
      {!picking && seeds.length > 0 && (
        <div className="seeds">
          <p id="seeds">{plants.length ? 'Still seeds this week' : 'Or sow one of these'}</p>
          <ul aria-labelledby="seeds">
            {seeds.map((p) => <li key={p.id}><button type="button" aria-label={`Add ${p.name} to ${slot}`} onClick={() => onSow(p)}><Seed />{p.name}</button></li>)}
          </ul>
          <button type="button" className="link" onClick={onMoreSeeds}>More seeds</button>
        </div>
      )}
    </section>
  );
}
