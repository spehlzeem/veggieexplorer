---
name: Veggie Explorer
description: Pick plants by sight or type a meal to log it.
colors:
  ink: "#143f2c"
  leaf: "#36762e"
  tender: "#dff2d0"
  soil: "#103f2b"
  leaf-pale: "#c5e69d"
  twine: "#78a35a"
  white: "#ffffff"
  wash: "#f2f8ef"
  bark: "#536b5d"
  line: "#dce8dd"
  mist: "#c4dbc9"
typography:
  display:
    fontFamily: "'Newsreader Variable', Georgia, serif"
    fontSize: "clamp(54px, 6.8vw, 96px)"
    fontWeight: 460
    lineHeight: 1
    letterSpacing: "-0.04em"
  headline:
    fontFamily: "'Newsreader Variable', Georgia, serif"
    fontSize: "clamp(46px, 5.4vw, 76px)"
    fontWeight: 400
    lineHeight: 0.98
    letterSpacing: "-0.03em"
  title:
    fontFamily: "'Newsreader Variable', Georgia, serif"
    fontSize: "20px"
    fontWeight: 450
    lineHeight: 1.2
  prose:
    fontFamily: "'Newsreader Variable', Georgia, serif"
    fontSize: "18.5px"
    fontWeight: 400
    lineHeight: 1.58
  body:
    fontFamily: "'Instrument Sans Variable', 'Helvetica Neue', Arial, sans-serif"
    fontSize: "16px"
    fontWeight: 400
    lineHeight: 1.5
  label:
    fontFamily: "'Instrument Sans Variable', 'Helvetica Neue', Arial, sans-serif"
    fontSize: "15px"
    fontWeight: 550
    lineHeight: 1.5
  pick:
    fontFamily: "'Instrument Sans Variable', 'Helvetica Neue', Arial, sans-serif"
    fontSize: "16px"
    fontWeight: 550
    lineHeight: 1.2
rounded:
  toast: "14px"
  menu: "16px"
  pick: "24px"
  button: "28px"
  meal: "40px"
  field: "48px"
  circle: "50%"
spacing:
  xs: "4px"
  sm: "8px"
  md: "12px"
  lg: "16px"
  xl: "20px"
  xxl: "24px"
components:
  button-primary:
    backgroundColor: "{colors.ink}"
    textColor: "{colors.white}"
    rounded: "{rounded.button}"
    padding: "0 22px"
  button-icon:
    textColor: "{colors.bark}"
    size: "44px"
  button-submit:
    backgroundColor: "{colors.ink}"
    textColor: "{colors.white}"
    rounded: "{rounded.circle}"
    size: "54px"
  button-submit-hover:
    backgroundColor: "{colors.leaf}"
  button-submit-disabled:
    backgroundColor: "{colors.wash}"
    textColor: "{colors.bark}"
  navigation:
    textColor: "{colors.bark}"
  meal:
    typography: "{typography.label}"
    textColor: "{colors.bark}"
    rounded: "{rounded.meal}"
    padding: "0 17px"
  meal-selected:
    textColor: "{colors.ink}"
    backgroundColor: "{colors.tender}"
  search:
    backgroundColor: "{colors.white}"
    textColor: "{colors.ink}"
    rounded: "{rounded.field}"
    height: "72px"
    padding: "0 9px 0 24px"
  suggestions:
    backgroundColor: "{colors.white}"
    rounded: "{rounded.menu}"
  dish:
    backgroundColor: "{colors.tender}"
    textColor: "{colors.ink}"
    rounded: "{rounded.pick}"
    padding: "8px 16px"
  pick:
    typography: "{typography.pick}"
    textColor: "{colors.white}"
    rounded: "{rounded.pick}"
    padding: "5px 9px"
  pick-selected:
    backgroundColor: "{colors.tender}"
    textColor: "{colors.ink}"
  guide-portrait:
    typography: "{typography.title}"
    textColor: "{colors.ink}"
---

# Design System: Veggie Explorer

## Overview

**Creative North Star: "The edible garden"**

A plant is a control. The same drawing people pick from the garden appears in search, in their meal and in the field guide. Leaves spread into white space. A straight edge of dark green reveals the roots.

Keep the garden playful and the controls quiet. Give each plant a readable name, keep actions close to the drawing and let a check mark show what went into the meal.

**Key Characteristics**

- Original plant portraits with visible roots
- White space above a continuous band of green
- Serif stories and compact sans serif controls

## Colors

The illustrations supply the reds, purples and yellows. Green carries the interface.

### Primary

- **Forest ink** colors text and solid buttons. **Leaf green** marks actions, focus and italic emphasis.
- **Tender green** fills the active meal, highlighted plant and dish action.

### Secondary

- **Deep soil** sits behind roots and meal details. **Pale leaf** marks focus there.
- **Green twine** underlines links and active filters.

### Neutral

- **White** gives foliage room and keeps names legible on soil. **Garden wash** groups logged plants.
- **Bark** softens secondary text on white. **Mist** serves that role on soil. **Fine sage** separates rows on white.

**The soil line rule.** Align the change from white to green with the plant’s stem base (230 of 420 SVG units). Keep that point fixed when a plant scales or sways.

## Typography

Use Newsreader for questions, plant stories and guide names. The large question takes a short italic accent. Set story text in a narrow column (up to 62ch) with a larger italic lead (26px).

Use Instrument Sans for actions, dates, counts and ingredient controls. Keep tabular figures in the weekly tally. On phones the question scales down (40–58px) and search text stays at reading size (16px).

## Layout

Center the working controls between the tallest plants. Cap search width (630px) and let the garden span the page. Show nine quick picks on wide screens, seven at tablet widths (up to 940px) and five on phones (up to 760px). Shuffle changes the middle plants. Let longer results scroll sideways.

Stack meal details and story at narrower widths (up to 1080px). On phones move navigation to the bottom, reserve the safe area and stack each pick icon above its name. On short screens reduce the space above the plants and the depth of soil.

## Elevation & Depth

The garden and guide sit flat. Roots fade into the soil before they meet labels. A soft shadow lifts the search field, its menu and floating Undo. Focus strengthens the field’s green edge. Give other controls a visible outline (2px with a 3px offset).

## Shapes

Use full curves for search and meal choices, circles for the submit arrow and check marks, and square edges for guide portraits. Draw control icons with rounded strokes (1.6 units on a 20-unit grid).

## Components

### Plant controls

Make the drawing and name one target. Hover and keyboard focus tip the plant slightly (2°) and enlarge it (5%). On soil, outline the focused label in white. Pressing a plant in the garden toggles its check. In search, the highlighted option keeps its plus until the user chooses it.

### Search and dishes

Pair the field with a circular submit button. Show plant matches in the garden and mixed suggestions in a menu with small portraits. Arrow keys move the highlight, Enter chooses and Escape closes. A dish previews individual plants and offers to add the missing ingredients together.

### Meals and navigation

Give the active meal a pale fill. Mark the current page with heavier type and a thin green line. Keep date arrows and meal choices easy to tap (at least 44px high). Place Undo near the garden controls and float it when those controls scroll away.

### Logged plants and stories

Underline the plant whose story is open. Keep the three creatures beside the meal on wide screens and below it on phones. Pair each creature with its name and mood. Use the same plant portrait in the field guide, with the common name below.

Reveal roots before shoots. Pause offscreen swaying and disable animations and transitions when reduced motion is requested.

## Do's and Don'ts

- **Do** keep the same plant recognizable from its first search result to its story.
- **Do** keep focus visible against both white and soil.
- **Don't** let the roots obscure a plant name.
- **Don't** use color alone to tell someone what they logged.
