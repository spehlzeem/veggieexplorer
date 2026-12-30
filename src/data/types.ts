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
  sources: Source[];
}

export interface Plant {
  id: string;
  name: string;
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
