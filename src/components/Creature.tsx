import { useEffect, useRef, useState } from 'react';
import { creatureArt } from '../art/art';
import { useStillOffscreen } from '../lib/hooks';
import type { DoshaId, Mood } from '../lib/moods';

interface Props {
  dosha: DoshaId;
  mood: Mood;
  /** Each new value makes it answer once, in its own way. */
  greet?: number;
}

/** Drawn as a puppet by tools/art and moved by creatures.css. */
export function Creature({ dosha, mood, greet = 0 }: Props) {
  const ref = useRef<HTMLSpanElement>(null);
  const [hello, setHello] = useState(false);
  useStillOffscreen(ref);
  useEffect(() => {
    if (!greet) return;
    setHello(true);
    const done = setTimeout(() => setHello(false), 1500);
    return () => clearTimeout(done);
  }, [greet]);
  return <span ref={ref} className="creature" data-creature={dosha} data-mood={mood} data-hello={hello || undefined} dangerouslySetInnerHTML={{ __html: creatureArt[dosha] }} />;
}
