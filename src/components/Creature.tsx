import { creatureArt } from '../art/art';
import type { DoshaId, Mood } from '../lib/moods';

/** Drawn by tools/art. The data-mood attribute picks the eyes and the weather around it. */
export function Creature({ dosha, mood }: { dosha: DoshaId; mood: Mood }) {
  return <div className="creature" data-mood={mood} dangerouslySetInnerHTML={{ __html: creatureArt[dosha] }} />;
}
