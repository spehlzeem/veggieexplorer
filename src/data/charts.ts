import type { Source } from './types';

/** The charts behind most dosha labels. Lists disagree; see docs/research.md. */
export const CHARTS: Source[] = [
  { title: 'Vata chart', url: 'https://www.ayurvedic-dr.com/food-guidelines-for-vata-dosha/' },
  { title: 'Pitta chart', url: 'https://www.ayurvedic-dr.com/food-guidelines-for-pitta-dosha/' },
  { title: 'Kapha chart', url: 'https://www.ayurvedic-dr.com/food-guidelines-for-kapha-dosha/' },
];

/** A second practitioner chart, used where the first is silent or less exact. */
export const BANYAN: Source[] = ['vata', 'pitta', 'kapha'].map((d) => ({
  title: `Banyan Botanicals chart: ${d}`,
  url: `https://www.banyanbotanicals.com/pages/ayurvedic-${d}-pacifying-foods`,
}));

/** Where the first eleven "feeds" lines were checked. Later plants name their own source. */
export const NUTRIENTS: Source = { title: 'Nutrients: USDA FoodData Central', url: 'https://fdc.nal.usda.gov/' };
