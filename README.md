# Veggie Explorer

Log what you ate and it comes apart into the living plants that made it. Each plant has a story, three creatures react to the meal, and a vine climbs one knot for every different plant in the week. The goal is thirty.

## Run it

```bash
npm install
npm run dev
```

`npm test` runs the tests and `npm run build` makes the production files in `dist`.

## How it fits together

| Where | What |
|---|---|
| `src/data/storied.ts` | Plants with a story, a drawing and sources |
| `src/data/unwritten.ts` | Plants it recognizes but has no story for yet |
| `src/data/recipes.ts` | What it guesses is in a salad or a burrito |
| `src/lib/parse.ts` | Turns "salad with corn, no onion" into plants |
| `src/lib/moods.ts` | How a meal moves vata, pitta and kapha |
| `src/lib/store.ts` | Saves meals in the browser (`localStorage`) |
| `tools/art/build_art.py` | Draws everything in `src/art` |
| `docs/research.md` | Evidence, sources and open questions |

## Add a plant's story

1. Move its row from `unwritten.ts` to `storied.ts`. Keep the same `id`, so meals already logged pick up the story. Write the story and name its sources.
2. Add a drawing function to `PL` in `build_art.py` under that `id`, then run `python3 tools/art/build_art.py`.

Meals live only in the browser they were logged in. Clearing site data deletes them.
