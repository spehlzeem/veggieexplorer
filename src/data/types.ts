/**
 * How a plant pulls on vata, pitta and kapha, in that order.
 * '-' settles, '0' is mild, '+' stirs. "--+" settles vata and pitta and stirs kapha.
 */
type Sign = '-' | '0' | '+';
export type Pull = `${Sign}${Sign}${Sign}`;

export interface Source {
  title: string;
  url: string;
}

export interface Story {
  latin: string;
  family: string;
  part: string;
  description: string;
  history: string;
  living: string;
  nature: string;
  feeds: string;
  /** Something to try or notice with the real plant in hand. */
  look: string;
  kitchen: string;
  sources: Source[];
}

export type Kind = 'vegetable' | 'fruit' | 'grain' | 'bean' | 'nut' | 'herb' | 'spice';

export interface Plant {
  id: string;
  name: string;
  /** Where it sits in the field guide. Every plant with a story has one. */
  kind?: Kind;
  /** Other words people type for it. Plurals of the name and aliases are matched already. */
  aliases: string[];
  /** Missing when no chart we trust lists it. The plant still counts toward thirty. */
  pull?: { cooked?: Pull; raw?: Pull };
  /** The charts behind `pull`, when they are not the usual ones. */
  charts?: Source[];
  /** The name is already plural, as in "Oats stir vata". */
  many?: boolean;
  story?: Story;
}
