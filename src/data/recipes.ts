import type { MealPlant } from '../lib/meals';

export interface Recipe {
  name: string;
  /** Other ways people say it. */
  also?: string[];
  plants: MealPlant[];
  /** Raw is the usual way to eat what is in it. */
  raw: boolean;
  /** Loose words that are clear in this dish and vague outside it. */
  means: Record<string, string>;
}

const PEPPERS = { pepper: 'pepper', peppers: 'pepper' };
const cooked = (name: string, ids: string, more: Partial<Recipe> = {}): Recipe => ({ name, raw: false, means: PEPPERS, ...more, plants: ids.split(' ').map((id) => ({ id, raw: false })) });
const raw = (name: string, ids: string, more: Partial<Recipe> = {}): Recipe => ({ name, raw: true, means: PEPPERS, ...more, plants: ids.split(' ').map((id) => ({ id, raw: true })) });

/** A typical version of each dish. People take out what was not in theirs. Longest names first, so "fruit salad" is not a salad. */
export const RECIPES: Recipe[] = [
  raw('salad', 'lettuce radish cucumber tomato carrot', { means: { ...PEPPERS, greens: 'lettuce' } }),
  raw('greek salad', 'tomato cucumber onion pepper olive oregano'),
  raw('fruit salad', 'apple orange grape strawberry banana'),
  raw('coleslaw', 'cabbage carrot onion', { also: ['slaw'] }),
  raw('salsa', 'tomato onion cilantro green-chili lime'),
  raw('smoothie', 'banana strawberry blueberry spinach'),
  raw('gazpacho', 'tomato cucumber pepper onion garlic'),
  raw('tabbouleh', 'parsley mint tomato wheat lemon', { also: ['tabouli'] }),
  raw('pesto', 'basil garlic pine-nut'),
  cooked('burrito', 'bean corn pepper onion cilantro avocado', { means: { ...PEPPERS, beans: 'bean', bean: 'bean' } }),
  cooked('burrito bowl', 'bean corn pepper onion cilantro avocado rice', { means: { ...PEPPERS, beans: 'bean', bean: 'bean' } }),
  cooked('tacos', 'corn onion cilantro green-chili lime', { also: ['taco'] }),
  cooked('pizza', 'wheat tomato garlic basil oregano'),
  cooked('spaghetti', 'wheat tomato garlic onion basil', { also: ['pasta', 'marinara', 'penne'] }),
  cooked('lasagna', 'wheat tomato spinach garlic onion basil', { also: ['lasagne'] }),
  cooked('curry', 'onion garlic ginger tomato turmeric cumin coriander-seed green-chili'),
  cooked('stir fry', 'broccoli pepper carrot onion garlic ginger', { also: ['stirfry'] }),
  cooked('fried rice', 'rice peas carrot onion garlic'),
  cooked('minestrone', 'tomato carrot celery onion zucchini white-beans wheat'),
  cooked('vegetable soup', 'carrot celery onion potato tomato', { also: ['veggie soup'] }),
  cooked('lentil soup', 'lentils carrot celery onion garlic'),
  cooked('ratatouille', 'eggplant zucchini tomato pepper onion garlic thyme'),
  cooked('borscht', 'beet cabbage potato carrot onion dill'),
  cooked('falafel', 'chickpeas parsley onion garlic cumin coriander-seed'),
  cooked('ramen', 'wheat scallion seaweed corn garlic ginger'),
  cooked('pad thai', 'rice peanut scallion lime green-chili'),
  cooked('sushi', 'rice seaweed cucumber avocado'),
  cooked('samosa', 'wheat potato peas onion cumin ginger'),
  cooked('kimchi', 'cabbage daikon garlic ginger green-chili scallion'),
  cooked('shakshuka', 'tomato pepper onion garlic cumin'),
  cooked('roasted vegetables', 'carrot potato broccoli onion', { also: ['roast vegetables', 'roasted veggies', 'roast veggies'] }),
  cooked('granola', 'oats almond walnut'),
  cooked('fries', 'potato', { also: ['french fries'] }),
].sort((a, b) => b.name.length - a.name.length);
