import { BANYAN } from './charts';
import type { Plant, Pull } from './types';

type Row = [name: string, aliases?: string[], cooked?: Pull, raw?: Pull];

/** On the first chart, but still waiting for a story and a drawing. */
const CHARTED: Row[] = [
  ['Artichoke', [], '+--'],
  ['Bitter melon', ['bitter gourd'], '+--'],
  ['Brussels sprouts', ['brussel sprout'], '+--'],
  ['Burdock', ['burdock root', 'gobo'], '++-'],
  ['Daikon', ['daikon radish', 'white radish'], '0+-', '++-'],
  ['Dandelion greens', [], '+--'],
  ['Green beans', ['string bean'], '---'],
  ['Horseradish', [], '++-'],
  ['Jerusalem artichoke', ['sunchoke'], '0--'],
  ['Kohlrabi', [], '++-'],
  ['Leek', [], '---', '++-'],
  ['Mustard greens', [], '0+-'],
  ['Parsnip', [], '--+'],
  ['Banana', [], undefined, '-++'],
  ['Coconut', ['coconut milk'], '--+'],
  ['Cranberry', [], '++-'],
  ['Grapefruit', [], undefined, '-++'],
  ['Kiwi', ['kiwifruit'], undefined, '-++'],
  ['Mango', [], undefined, '--+'],
  ['Papaya', [], undefined, '-0+'],
  ['Peach', [], undefined, '-+-'],
  ['Pear', [], undefined, '+--'],
  ['Pineapple', [], undefined, '--+'],
  ['Pomegranate', ['pomegranate seed'], undefined, '+--'],
  ['Rhubarb', [], '-++'],
  ['Watermelon', [], undefined, '+-+'],
];

/** On the Banyan chart. Fruit is labeled as sweet and ripe, dates and figs as fresh, oats as cooked. */
const BANYAN_CHARTED: Row[] = [
  ['Rutabaga', ['swede'], '---'], ['Turnip', [], '++-'], ['Watercress', [], '---'],
  ['Blackberry', [], '---'], ['Blueberry', [], '---'], ['Cherry', [], '---'], ['Raspberry', [], '---'], ['Strawberry', [], '---'],
  ['Grape', [], '---'], ['Lemon', [], '-+-'], ['Lime', [], '---'], ['Orange', [], '--+'], ['Plum', [], '--+'], ['Date', [], '--+'], ['Fig', [], '--+'],
  ['Chickpeas', ['garbanzo bean', 'hummus'], '+--'], ['Kidney beans', [], '+-+'], ['Mung beans', [], '---'], ['Pinto beans', [], '+--'],
  ['Barley', [], '+--'], ['Buckwheat', [], '++-'], ['Millet', [], '++-'], ['Oats', ['oat', 'oatmeal'], '--+'], ['Quinoa', [], '---'],
  ['Wheat', ['flour tortilla', 'whole wheat'], '--+'],
  ['Cashew', [], '-++'], ['Peanut', ['peanut butter'], '-++'], ['Pecan', [], '-++'], ['Pistachio', [], '-++'], ['Walnut', [], '-++'],
  ['Sesame', ['sesame seed', 'tahini'], '-++'], ['Pumpkin seeds', ['pepitas'], '---'], ['Sunflower seeds', [], '---'],
  ['Basil', [], '---'], ['Bay leaf', ['bay leaves'], '-+-'], ['Coriander seed', ['coriander'], '---'], ['Dill', [], '---'], ['Fenugreek', ['methi'], '++-'],
  ['Mint', ['peppermint', 'spearmint'], '---'], ['Oregano', [], '-+-'], ['Parsley', [], '---'], ['Rosemary', [], '-+-'], ['Thyme', [], '-+-'], ['Vanilla', [], '---'],
];

/** Counted toward thirty. No dosha label until a source covers all three. */
const UNCHARTED: Row[] = [
  ['Apricot'],
  ['Arugula', ['rocket']], ['Bok choy', ['pak choi']], ['Butternut squash'], ['Cassava', ['yuca']], ['Celeriac', ['celery root']], ['Chard', ['swiss chard']],
  ['Collard greens', ['collards']], ['Endive'], ['Jicama'], ['Lotus root'], ['Moringa'], ['Mushroom'], ['Nopales', ['cactus pad']], ['Olive'], ['Plantain'],
  ['Scallion', ['green onion', 'spring onion']], ['Seaweed', ['nori', 'kelp']], ['Shallot'], ['Taro', ['taro root']],
  ['Adzuki beans'], ['Edamame'], ['Lentils', ['dal']], ['Lima beans'], ['Soybeans', ['tofu', 'tempeh']], ['White beans', ['cannellini bean', 'navy bean']],
  ['Amaranth'], ['Rye'],
  ['Almond'], ['Brazil nut'], ['Chia', ['chia seed']], ['Flaxseed', ['flax']], ['Hazelnut'], ['Pine nut'],
  ['Allspice'], ['Caraway'], ['Curry leaf', ['curry leaves']], ['Lemongrass'], ['Sage'], ['Star anise'], ['Sumac'],
];

const MANY = /(greens|beans|chickpeas|seeds|sprouts|lentils|oats|nopales)$/i;

export const slug = (name: string) => name.trim().toLowerCase().replace(/[^\p{L}\p{N}]+/gu, '-').replace(/^-|-$/g, '');

const toPlant = ([name, aliases = [], cooked, raw]: Row): Plant => ({
  id: slug(name),
  name,
  aliases,
  ...(cooked || raw ? { pull: { ...(cooked && { cooked }), ...(raw && { raw }) } } : {}),
  ...(MANY.test(name) ? { many: true } : {}),
});

export const UNWRITTEN: Plant[] = [
  ...CHARTED.map(toPlant),
  ...BANYAN_CHARTED.map((row) => ({ ...toPlant(row), charts: BANYAN })),
  ...UNCHARTED.map(toPlant),
];
