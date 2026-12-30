import { useEffect, useRef, useState } from 'react';
import { plantImage, soil, usePlantArt } from '../art/art';
import { plantById, STORIED } from '../data/plants';
import { useStillOffscreen } from '../lib/hooks';
import { plantOption, type offer, type Option } from '../lib/options';
import type { MealPlant, Slot } from '../lib/meals';
import { Creature } from './Creature';
import { Icon } from './Icon';

const firstBed = ['tomato', 'dill', 'eggplant', 'carrot', 'strawberry', 'radish', 'broccoli', 'lemon', 'peas'];
const plants = [...firstBed.slice(1, -1), ...STORIED.map((p) => p.id).filter((id) => !firstBed.includes(id))];

// Keep the climbing plants at the edges. Stagger the sets on small screens
// so even the ingredients hidden between mobile columns can be picked.
function nextBed(start: number) {
  const step = window.innerWidth <= 760 ? 3 : window.innerWidth <= 940 ? 5 : 7;
  return (start + step) % plants.length;
}

function planting(start: number) {
  const middle = Array.from({ length: 7 }, (_, j) => plants[(start + j) % plants.length]!);
  return ['tomato', ...middle, 'peas'];
}

function Stalk({ id, perch }: { id: string; perch: boolean }) {
  const svg = usePlantArt(id);
  return (
    <span className="stalk" aria-hidden="true">
      {svg ? <span className="shoot" dangerouslySetInnerHTML={{ __html: svg }} /> : <img className="shoot" src={plantImage(id)} alt="" />}
      {perch && <span className="perch"><Creature dosha="vata" mood="calm" /></span>}
    </span>
  );
}

export interface Matches {
  options: Option[];
  selected: number;
  listId: string;
  onPoint: (at: number) => void;
  onPick: (option: Option) => void;
}

interface Props {
  around: Parameters<typeof offer>[1];
  slot: Slot;
  feedback: React.ReactNode;
  children: React.ReactNode;
  matches?: Matches | undefined;
  preview?: Option | undefined;
  onView: () => void;
  onAdd: (option: Option) => void;
  onRemove: (id: string) => void;
}

/** The scene doubles as the combobox list when every suggestion is a plant.
 * A dish previews its ingredients instead, so a single ingredient can be picked too. */
export function PickingGarden({ children, feedback, around, slot, matches, preview, onAdd, onRemove, onView }: Props) {
  const [bed, setBed] = useState(0);
  const scene = useRef<HTMLElement>(null);
  const tools = useRef<HTMLDivElement>(null);
  const strip = useRef<HTMLDivElement>(null);
  useStillOffscreen(scene);
  useStillOffscreen(tools);
  const browsing = !matches && !preview;
  const ids = matches?.options.map((o) => o.key) ?? preview?.plants.map((p) => p.id) ?? planting(bed);
  const key = ids.join(' ');
  const pressed = (id: string) => around.plate.some((p) => p.id === id);
  function toggle(id: string, ingredient?: MealPlant) {
    if (pressed(id)) onRemove(id);
    else onAdd({ ...plantOption(plantById(id), [], around, ingredient?.raw), slot });
  }

  useEffect(() => {
    if (strip.current) strip.current.scrollLeft = 0;
  }, [key]);
  useEffect(() => {
    const box = strip.current;
    const active = box?.querySelector<HTMLElement>('[aria-selected="true"]');
    if (!box || !active) return;
    const left = active.offsetLeft;
    if (left < box.scrollLeft || left + active.offsetWidth > box.scrollLeft + box.clientWidth)
      box.scrollLeft = left - (box.clientWidth - active.offsetWidth) / 2;
  }, [matches?.selected, key]);

  return (
    <section className="picking" ref={scene} data-mode={browsing ? 'browse' : matches ? 'matches' : 'preview'} aria-label="Pick a plant">
      <div className="pick-tools" ref={tools}>
        {browsing ? (
          <>
            {around.plate.length ? (
              <button type="button" onClick={onView}>View {slot} ({around.plate.length})<Icon name="down" /></button>
            ) : <span>Or pick from the garden</span>}
            <button type="button" onClick={() => setBed(nextBed)}>
              <Icon name="swap" />Shuffle
            </button>
          </>
        ) : matches ? (
          <span role="status">{ids.length === 1 ? '1 match' : `${ids.length} matches`}{matches.options[0]!.plants.length > 1 && ` · ${matches.options[0]!.note}`}</span>
        ) : children || <span>Pick individual plants below</span>}
        {feedback}
      </div>
      <div className="earth" aria-hidden="true" dangerouslySetInnerHTML={{ __html: soil }} />
      <div ref={strip} className="crop" role={matches ? 'listbox' : 'group'} id={matches?.listId}
        aria-label={matches ? 'Matching plants' : 'Quick picks'}>
        {ids.map((id, i) => {
          const name = plantById(id).name;
          const selected = matches ? matches.selected === i : pressed(id);
          const picture = (
            <>
              <Stalk id={id} perch={browsing && id === 'peas'} />
              <span className="pick-name">
                <Icon name={!matches && selected ? 'check' : 'plus'} />{name}
              </span>
            </>
          );
          return matches ? (
            <div className="pick" key={id} role="option" aria-label={`${name}, ${matches.options[i]!.note}`} id={`${matches.listId}-${i}`} aria-selected={selected}
              onPointerDown={(e) => e.preventDefault()} onPointerMove={(e) => { if (e.pointerType === 'mouse') matches.onPoint(i); }}
              onClick={() => matches.onPick(matches.options[i]!)}>{picture}</div>
          ) : (
            <button className="pick" key={id} type="button" aria-pressed={selected}
              aria-label={selected ? `Take ${name} out of ${slot}` : `Add ${name} to ${slot}`}
              onClick={() => toggle(id, preview?.plants[i])}>{picture}</button>
          );
        })}
      </div>
    </section>
  );
}
