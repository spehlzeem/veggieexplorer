import { useEffect, useState } from 'react';
import kapha from './creatures/kapha.svg?raw';
import pitta from './creatures/pitta.svg?raw';
import vata from './creatures/vata.svg?raw';
import soil from './soil.svg?raw';

const images = import.meta.glob<string>('./plants/*.svg', { query: '?url', import: 'default', eager: true });
export const plantImage = (id: string): string => images[`./plants/${id}.svg`] ?? images['./plants/seedling.svg']!;

/** Drawings that sway have to be inline. Each is fetched once, when a plant first appears. */
const drawn = new Map<string, Promise<string>>();
function draw(src: string): Promise<string> {
  const known = drawn.get(src);
  if (known) return known;
  const art = fetch(src).then((r) => (r.ok ? r.text() : Promise.reject(new Error(`No drawing at ${src}`))));
  art.catch(() => drawn.delete(src));
  drawn.set(src, art);
  return art;
}

export function usePlantArt(id: string): string | undefined {
  const src = plantImage(id);
  const [art, setArt] = useState<{ src: string; svg: string }>();
  useEffect(() => {
    let here = true;
    draw(src).then((svg) => here && setArt({ src, svg }), () => {});
    return () => {
      here = false;
    };
  }, [src]);
  return art?.src === src ? art.svg : undefined;
}

export const creatureArt = { vata, pitta, kapha };
export { soil };
