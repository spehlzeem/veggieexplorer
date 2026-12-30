import { useEffect, useRef, useState } from 'react';
import { soil, usePlantArt } from '../art/art';
import { plantById } from '../data/plants';
import { useStillOffscreen } from '../lib/hooks';
import type { MealPlant } from '../lib/meals';
import { DOSHAS, MOOD_WORD, type DoshaId, type Reading } from '../lib/moods';
import { Creature } from './Creature';

function Living({ id, order }: { id: string; order: number }) {
  const art = usePlantArt(id);
  return <span className="living" data-drawn={art ? '' : undefined} style={{ '--order': Math.min(order, 9) } as React.CSSProperties} dangerouslySetInnerHTML={{ __html: art ?? '' }} />;
}

interface Props {
  plants: MealPlant[];
  chosen?: string | undefined;
  onChoose: (id: string) => void;
  empty: string;
  reading: Reading;
  /** Counts up for each creature every time a plant that moves it goes in. */
  greet: Record<DoshaId, number>;
}

/** One scene: the meal as it stood in the ground, and the three creatures that live beside it. */
export function Garden({ plants, chosen, onChoose, empty, reading, greet }: Props) {
  const scene = useRef<HTMLElement>(null);
  const row = useRef<HTMLUListElement>(null);
  const [asked, setAsked] = useState<DoshaId>();
  const [hello, setHello] = useState<Record<string, number>>({});
  useStillOffscreen(scene);

  // Bring a newly chosen plant into view without moving the page.
  useEffect(() => {
    const here = row.current?.querySelector<HTMLElement>('[aria-pressed="true"]')?.parentElement;
    const box = row.current;
    if (!here || !box) return;
    const left = here.offsetLeft - (box.clientWidth - here.offsetWidth) / 2;
    if (here.offsetLeft < box.scrollLeft || here.offsetLeft + here.offsetWidth > box.scrollLeft + box.clientWidth) box.scrollTo?.({ left, behavior: 'smooth' });
  }, [chosen]);

  const about = DOSHAS.find((d) => d.id === asked);
  return (
    <section className="garden" ref={scene} aria-label="Your meal, growing">
      <div className="soil" aria-hidden="true" dangerouslySetInnerHTML={{ __html: soil }} />
      <div className="scene">
        {plants.length ? (
          <ul className="row" ref={row} aria-label="Plants in this meal">
            {plants.map(({ id }, i) => (
              <li key={id}>
                <button type="button" aria-pressed={id === chosen} onClick={() => onChoose(id)}>
                  <Living id={id} order={i} />
                  <span className="plant-name">{plantById(id).name}</span>
                </button>
              </li>
            ))}
          </ul>
        ) : (
          <div className="fallow">
            <Living id="seedling" order={0} />
            <p>{empty}</p>
          </div>
        )}
        <div className="company">
          <ul aria-label="The three doshas">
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
        </div>
      </div>
      <div className="about" id="about-dosha" aria-live="polite">
        {about && (
          <p>
            <strong>{about.name}, {about.element}.</strong> {about.about} The idea comes from Ayurveda, a traditional medicine of India. It is a way of looking at food, not medical advice.
          </p>
        )}
      </div>
    </section>
  );
}
