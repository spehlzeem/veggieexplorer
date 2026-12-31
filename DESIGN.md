---
name: Veggie Explorer
description: A page that starts bare and grows as you log what you ate.
colors:
  ink: "#2b2019"
  bark: "#6a5848"
  twine: "#b98f5c"
  line: "#e6dccb"
  edge: "#9c8364"
  soil: "#38281c"
  leaf: "#47702f"
  leaf-pale: "#c4d79c"
  white: "#ffffff"
typography:
  question: { fontFamily: "Newsreader Variable", fontSize: "68px", fontWeight: 400 }
  title: { fontFamily: "Newsreader Variable", fontSize: "clamp(46px, 5.4vw, 76px)", fontWeight: 400 }
  prose: { fontFamily: "Newsreader Variable", fontSize: "18.5px", lineHeight: 1.58 }
  body: { fontFamily: "Instrument Sans Variable", fontSize: "16px", lineHeight: 1.5 }
rounded:
  control: "3px"
---

# Design: Veggie Explorer

## The idea: you grow the site by logging

An empty week is white space, a length of bare twine and a strip of brown soil with seeds in it. Everything green has been eaten. If something green is on the page and the person did not log it, it should not be there. The exceptions are search results, a dish being previewed, and the field guide, because those are plants being looked at.

What grows, in `week.size` from 0 to 30:

| Part | How it grows | Where |
|---|---|---|
| Vine | One leaf cluster for each plant. From 1080px it climbs the left side (7), crosses the top (16) and comes down the right (7). Narrower screens use one strand across the top. | `Vine.tsx` |
| Meadow | Every plant this week stands small and pale behind the meal, and keeps its place as others come up. | `Garden.tsx` |
| Meal | The plants of the open meal stand in front at full size, roots first, then shoots. | `Garden.tsx` |
| Creatures | They arrive with the first plant in a meal. | `Garden.tsx` |
| Mark | A seed beside the name, then a sprout that fills out. | `Icon.tsx` |
| Accent | `--growth` (0 to 1) turns the accent from bark to leaf. | `styles.css` |
| Page | The meal table and the story appear under the soil once there is a meal. | `Today.tsx` |

An earlier week shows the page as it had grown by the end of that week.

## Look

- White page, brown ink, twine hairlines, brown soil. Green is earned, so never use it for decoration.
- Newsreader for questions, names and stories. Instrument Sans for controls and labels.
- Corners are 3px. **No pills, chips, circles, tinted bubbles or icon badges.** A chosen tab is a word with a line under it.
- One soil line runs across the garden. Every drawing meets it at 230 of 420 units (54.76%).
- The plant drawings are loved. Do not restyle, recolor or crop them in the garden.

## Behavior

- One field takes a plant, a dish or a list. From 761px, matching plants stand up in the garden as options. On phones the keyboard would cover them, so they appear in a list.
- A dish shows its plants in the garden. Each can go in alone, and the button adds the rest.
- Seeds are plants not eaten this week. One tap sows one.
- Every change can be undone from the bar at the bottom left for about 20 seconds.
- Targets are at least 44px. Text contrast is at least 4.5:1. Reduced motion keeps every state and drops the movement.
