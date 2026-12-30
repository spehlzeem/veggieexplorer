import kapha from './creatures/kapha.svg?raw';
import pitta from './creatures/pitta.svg?raw';
import vata from './creatures/vata.svg?raw';
import soil from './soil.svg?raw';

const files = import.meta.glob<string>('./plants/*.svg', { query: '?raw', import: 'default', eager: true });

export const plantArt = (id: string): string => files[`./plants/${id}.svg`] ?? files['./plants/seedling.svg']!;
export const creatureArt = { vata, pitta, kapha };
export { soil };
