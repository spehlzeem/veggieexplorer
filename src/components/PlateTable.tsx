import { plantById } from '../data/plants';
import type { MealPlant } from '../lib/meals';
import { changesWithHeat, DOSHAS, pullOf, signs, type Sign } from '../lib/moods';
import { Icon } from './Icon';

const WORD: Record<Sign, string> = { [-1]: 'settles', 0: 'mild', 1: 'stirs' };

/** Filled stirs, open settles, a short line is mild. */
export function Mark({ sign }: { sign?: Sign | undefined }) {
  return (
    <span className="mark" title={sign === undefined ? 'No chart' : WORD[sign]}>
      <svg width="14" height="14" viewBox="0 0 14 14" aria-hidden="true">
        {sign === undefined ? <circle cx="7" cy="7" r="1" fill="currentColor" /> : sign === 0 ? <path d="M3.5 7 H10.5" stroke="currentColor" strokeWidth="1.6" strokeLinecap="round" />
          : <circle cx="7" cy="7" r="4.4" fill={sign > 0 ? 'currentColor' : 'none'} stroke="currentColor" strokeWidth="1.6" />}
      </svg>
      <span className="sr">{sign === undefined ? 'no chart' : WORD[sign]}</span>
    </span>
  );
}

interface Props {
  plants: MealPlant[];
  chosen?: string | undefined;
  isNew: (id: string) => boolean;
  onChoose: (id: string) => void;
  onPrepare: (id: string, raw: boolean) => void;
  onRemove: (id: string) => void;
}

export function PlateTable({ plants, chosen, isNew, onChoose, onPrepare, onRemove }: Props) {
  return (
    <table className="plate">
      <thead>
        <tr>
          <th scope="col">Plant</th>
          {DOSHAS.map((d) => <th key={d.id} scope="col" className="narrow-col">{d.name}</th>)}
          <th scope="col"><span className="sr">Prepared</span></th>
          <th scope="col"><span className="sr">Remove</span></th>
        </tr>
      </thead>
      <tbody>
        {plants.map(({ id, raw }) => {
          const plant = plantById(id);
          const pull = pullOf(plant, raw);
          const row = pull && signs(pull);
          return (
            <tr key={id} data-chosen={id === chosen || undefined}>
              <th scope="row">
                <button type="button" className="plate-name" aria-pressed={id === chosen} onClick={() => onChoose(id)}>{plant.name}</button>
                {isNew(id) && <small className="new">new</small>}
              </th>
              {DOSHAS.map((d, i) => <td key={d.id} className="narrow-col"><Mark sign={row?.[i]} /></td>)}
              <td className="prep">
                {changesWithHeat(plant) && (
                  <button type="button" aria-label={`${plant.name} is ${raw ? 'raw' : 'cooked'}. Change to ${raw ? 'cooked' : 'raw'}.`} onClick={() => onPrepare(id, !raw)}>{raw ? 'raw' : 'cooked'}</button>
                )}
              </td>
              <td className="end"><button type="button" className="icon-button" aria-label={`Remove ${plant.name}`} onClick={() => onRemove(id)}><Icon name="close" /></button></td>
            </tr>
          );
        })}
      </tbody>
    </table>
  );
}
