import type { Plant, Pull } from './types';

type Row = [name: string, aliases?: string[], cooked?: Pull, raw?: Pull];

/** On the vata, pitta and kapha charts, but still waiting for a story and a drawing. */
const CHARTED: Row[] = [
  ['Artichoke', [], '+--'],
  ['Asparagus', [], '---'],
  ['Bitter melon', ['bitter gourd'], '+--'],
  ['Brussels sprouts', ['brussel sprout'], '+--'],
  ['Burdock', ['burdock root', 'gobo'], '++-'],
  ['Cabbage', ['red cabbage', 'green cabbage'], '---', '+--'],
  ['Cauliflower', [], '0--', '+--'],
  ['Celery', [], '+--'],
  ['Daikon', ['daikon radish', 'white radish'], '0+-', '++-'],
  ['Dandelion greens', [], '+--'],
  ['Eggplant', ['aubergine'], '++-'],
  ['Fennel', [], '---', '+--'],
  ['Green beans', ['string bean'], '---'],
  ['Green chili', ['chili pepper', 'chile pepper', 'jalapeno'], '-+-'],
  ['Horseradish', [], '++-'],
  ['Jerusalem artichoke', ['sunchoke'], '0--'],
  ['Kohlrabi', [], '++-'],
  ['Leek', [], '---', '++-'],
  ['Mustard greens', [], '0+-'],
  ['Okra', [], '---'],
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

/** Counted toward thirty. No dosha label until a source covers all three. */
const UNCHARTED: Row[] = [
  ['Apricot'], ['Blackberry'], ['Blueberry'], ['Cherry'], ['Date'], ['Fig'], ['Grape'], ['Lemon'], ['Lime'],
  ['Orange'], ['Plum'], ['Raspberry'], ['Strawberry'],
  ['Arugula', ['rocket']], ['Bok choy', ['pak choi']], ['Butternut squash'], ['Chard', ['swiss chard']], ['Collard greens', ['collards']],
  ['Endive'], ['Mushroom'], ['Olive'], ['Peas', ['pea', 'green pea']], ['Pumpkin'], ['Rutabaga', ['swede']], ['Scallion', ['green onion', 'spring onion']],
  ['Seaweed', ['nori', 'kelp']], ['Shallot'], ['Turnip'], ['Watercress'], ['Zucchini', ['courgette']],
  ['Adzuki beans'], ['Chickpeas', ['garbanzo bean', 'hummus']], ['Edamame'], ['Kidney beans'], ['Lentils', ['dal']], ['Lima beans'], ['Mung beans'],
  ['Pinto beans'], ['Soybeans', ['tofu', 'tempeh']], ['White beans', ['cannellini bean', 'navy bean']],
  ['Amaranth'], ['Barley'], ['Buckwheat'], ['Millet'], ['Oats', ['oat', 'oatmeal']], ['Quinoa'], ['Rye'],
  ['Wheat', ['flour tortilla', 'whole wheat']],
  ['Almond'], ['Brazil nut'], ['Cashew'], ['Chia', ['chia seed']], ['Flaxseed', ['flax']], ['Hazelnut'], ['Peanut', ['peanut butter']], ['Pecan'],
  ['Pine nut'], ['Pistachio'], ['Pumpkin seeds', ['pepitas']], ['Sesame', ['sesame seed', 'tahini']], ['Sunflower seeds'], ['Walnut'],
  ['Basil'], ['Black pepper'], ['Cardamom'], ['Cinnamon'], ['Clove'], ['Coriander seed', ['coriander']], ['Cumin'], ['Dill'], ['Mint'], ['Oregano'],
  ['Parsley'], ['Rosemary'], ['Sage'], ['Thyme'], ['Turmeric'],
];

const MANY = /(greens|beans|peas|seeds|sprouts|lentils|oats)$/i;

export const slug = (name: string) => name.trim().toLowerCase().replace(/[^\p{L}\p{N}]+/gu, '-').replace(/^-|-$/g, '');

const toPlant = ([name, aliases = [], cooked, raw]: Row): Plant => ({
  id: slug(name),
  name,
  aliases,
  ...(cooked || raw ? { pull: { ...(cooked && { cooked }), ...(raw && { raw }) } } : {}),
  ...(MANY.test(name) ? { many: true } : {}),
});

export const UNWRITTEN: Plant[] = [...CHARTED, ...UNCHARTED].map(toPlant);
