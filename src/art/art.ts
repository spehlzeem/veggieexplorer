import kapha from './creatures/kapha.svg?raw';
import pitta from './creatures/pitta.svg?raw';
import vata from './creatures/vata.svg?raw';
import soil from './soil.svg?raw';

const files = import.meta.glob<string>('./plants/*.svg', { query: '?raw', import: 'default', eager: true });

/** The same drawings as image files, for places that show many at once and stay still. */
const images = import.meta.glob<string>('./plants/*.svg', { query: '?url', import: 'default', eager: true });

export const plantImage = (id: string): string => images[`./plants/${id}.svg`] ?? images['./plants/seedling.svg']!;
export const plantArt = (id: string): string => files[`./plants/${id}.svg`] ?? files['./plants/seedling.svg']!;
export const creatureArt = { vata, pitta, kapha };
export { soil };
