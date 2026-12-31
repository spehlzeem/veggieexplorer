# Veggie Explorer

Log what you ate and it comes apart into the living plants that made it. Each plant has a story, and three creatures react to the meal. The page itself grows with you: it starts bare on Monday, and every different plant adds a leaf to the vine around it and stands in the garden for the rest of the week. The goal is thirty.

## Run it

```bash
npm install
npm run dev
```

`npm test` runs the tests and `npm run build` makes the production files in `dist`.

## How it fits together

| Where | What |
|---|---|
| `src/data/storied.ts`, `gardenStories.ts`, `marketStories.ts`, `orchardStories.ts`, `spiceStories.ts` | Plants with a story, a drawing and sources |
| `src/data/charts.ts` | The dosha charts the labels come from |
| `src/data/unwritten.ts` | Plants it recognizes but has no story for yet |
| `src/data/recipes.ts` | What it guesses is in 33 common dishes |
| `src/data/notPlants.ts` | Foods it leaves out, like chicken |
| `src/views/` | The four pages: Today, This week, Field guide and one plant |
| `src/components/Adder.tsx`, `src/lib/options.ts` | The search field that adds plants, dishes and lists, and what it offers |
| `src/creatures.css` | How the three creatures move in each mood |
| `src/lib/plate.ts` | Every change to a meal, as pure functions so it can be undone |
| `src/lib/parse.ts` | Turns "salad with corn, no onion" into plants |
| `src/lib/moods.ts` | How a meal moves vata, pitta and kapha |
| `src/lib/store.ts` | Saves meals in the browser (`localStorage`) |
| `tools/art/build_art.py` | Draws the creatures, the vine, vegetables and spices |
| `tools/art/build_orchard.py` | Draws fruit, herbs, chickpeas and lentils with the same helpers |
| `docs/research.md` | Evidence, sources and open questions |

## Add a plant's story

1. Take the plant's row out of `unwritten.ts` and write its story in one of the story files, or in a new file listed in `plants.ts`. Keep the same `id`, so meals already logged pick up the story.
2. Give it a `kind`, a `look` (something to try with the real plant) and a `kitchen` note, and name its sources. Copy the `family` spelling from its relatives, because that is how cousins are found.
3. Add its drawing at `src/art/plants/<id>.svg`. The script does this for any function in `PL`: run `python3 tools/art/build_art.py`.
4. Run `npm test`. It checks that every story has a drawing, sources, a kind and a dosha label.

If sources disagree, say so in the story. If a dosha or Chinese medicine label cannot be found, leave it out or say it was not found.

Meals live only in the browser they were logged in. Clearing site data deletes them.
