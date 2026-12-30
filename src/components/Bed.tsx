import { plantArt, soil } from '../art/art';
import { plantById } from '../data/plants';
import type { MealPlant } from '../lib/meals';

interface Props {
  plants: MealPlant[];
  chosen?: string | undefined;
  onChoose: (id: string) => void;
}

/** The meal as it stood in the ground: one living plant for each one eaten. */
export function Bed({ plants, chosen, onChoose }: Props) {
  return (
    <div className="bed">
      <div className="soil" dangerouslySetInnerHTML={{ __html: soil }} />
      <ul className="row" aria-label="Plants in this meal">
        {plants.map(({ id }) => (
          <li key={id}>
            <button type="button" aria-pressed={id === chosen} onClick={() => onChoose(id)}>
              <span className="plant" dangerouslySetInnerHTML={{ __html: plantArt(id) }} />
              <span className="plant-name">{plantById(id).name}</span>
            </button>
          </li>
        ))}
      </ul>
    </div>
  );
}
