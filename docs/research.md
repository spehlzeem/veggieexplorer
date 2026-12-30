# Veggie Explorer: research notes

Gathered 30 December 2026. This is the evidence behind the design, and the rules the app should follow.

## 1. Thirty plants a week

- The number comes from the American Gut Project (McDonald et al., *mSystems*, 2018). People eating **more than 30 types of plants a week** had more diverse gut microbiomes than people eating **10 or fewer**. The groups were small: 41 and 44 people.
- It is an association. The researchers do not know whether raising your own diversity improves health.
- The study counted **all plants** (fruit, grains, legumes, nuts, herbs), not only vegetables. Thirty *vegetables* is a harder goal than the one studied.
- Counting herbs and spices as a quarter each is a popular convention, not a rule from the study.

**In the app:** the counter counts all plants by default. The week screen can switch to "Only vegetables".

## 2. Doshas and food

- Taste is the classical route from food to dosha:

| Taste | Vata | Pitta | Kapha |
|---|---|---|---|
| Sweet | settles | settles | stirs |
| Sour, salty | settles | stirs | stirs |
| Pungent | stirs | stirs | settles |
| Bitter, astringent | stirs | settles | settles |

- Practitioner food charts go vegetable by vegetable, and **preparation changes the answer**. Cooked beets suit pitta and raw beets do not. Cooked cabbage suits vata and raw cabbage does not.
- Charts disagree with each other, pitta most of all. Every dosha label needs a named source.

**In the app:** a plant carries raw or cooked where the chart treats them differently. "Favor" scores as settling (-1), "okay in moderation" as 0, and "avoid" as stirring (+1). The number of plants that stir or settle sets each creature's mood (section 8). That scoring is our design rule, not a classical one.

### Chart values used in the prototype

From the practitioner chart at ayurvedic-dr.com. `-` settles, `0` moderate, `+` stirs, in the order vata / pitta / kapha. The chart tells vata to avoid raw vegetables in general, so raw entries use `+` for vata unless it says otherwise.

| Vegetable | Cooked | Raw |
|---|---|---|
| Asparagus, green beans, okra | - - - | |
| Beet | - - - | + + - |
| Broccoli, celery, kale | + - - | |
| Burdock, kohlrabi | + + - | |
| Cabbage | - - - | + - - |
| Carrot | - - - | + 0 - |
| Cauliflower | 0 - - | + - - |
| Cucumber | | - - + |
| Daikon | 0 + - | + + - |
| Eggplant | + + - | |
| Fennel | - - - | + - - |
| Garlic | - + - | |
| Leek | - - - | + + - |
| Mustard greens | 0 + - | |
| Onion | 0 0 - | + + - |
| Parsnip, sweet potato | - - + | |

## 3. Chinese medicine

- Two properties matter most: **nature** (cold, cool, neutral, warm, hot: the effect after eating, not serving temperature) and **flavor** (sour, bitter, sweet, pungent, salty).
- Best source found: Hong Kong's Chinese Medicine Regulatory Office. Carrot is sweet and neutral, moistens the lungs and nourishes the liver. White radish is sweet and cool. Spinach is sweet and cool. Garlic and ginger are pungent and warm.
- Fennel, leek and kale as warm come from secondary sources that cite Pitchford's *Healing with Whole Foods*. Check them against the book.
- Beet: no reliable nature found. The app should say "not found" rather than guess.

## 4. Season and place

- Western teachers: **vata** from late fall into early winter, **kapha** from deep winter into spring, **pitta** from late spring into early fall. Reversed in the southern hemisphere.
- The classical calendar has six seasons built around the Indian climate, so it does not map neatly onto North America.
- Commonly listed vata signs: dry skin, restlessness or worry, light sleep, constipation. Pitta: irritability, strong appetite, sensitive skin. Kapha: sluggishness, congestion, oversleeping.

**In the app:** season copy says "you may notice", never "you have".

## 5. The dosha test

- Three self-report questionnaires had moderate test-retest reliability on **scores**, but reliability varied widely on the final **type**. Internal consistency was weak, kapha weakest.
- Fifteen Ayurvedic doctors assessing 20 people agreed poorly with each other. Questionnaires did better.

**In the app:** show the proportions of all three rather than one label. Ask separately about "most of your life" (prakriti) and "this past month" (vikriti). Make it easy to retake.

## 6. The books

- **Rebecca Wood, *The New Whole Foods Encyclopedia*** (2010): 1,000+ foods, covering selection, preparation, storage and medicinal use, drawing on Western, Ayurvedic and Chinese models. It is the closest model for the chapters. It is also in copyright: cite it and take facts from it, but write our own chapters and do not copy her text. Each chapter has a space for your own notes from your copy.
- **Michael Pollan**: story and origin first, nutrients second.
- **Dr. Michael Greger**: the Daily Dozen checklist, and claims tied to studies.

## 7. Honesty rules

1. Label tradition as tradition and research as research, on the same page.
2. NCCIH: few rigorous trials have tested Ayurvedic approaches. I found none testing dosha-based eating.
3. The app teaches food. It does not diagnose, and it does not recommend supplements; some Ayurvedic products contain toxic metals.

## Sources

- American Gut: https://pmc.ncbi.nlm.nih.gov/articles/PMC5954204/ and https://today.ucsd.edu/story/whats-in-your-gut
- What counts as a plant: https://www.zoe.com/learn/30-plants-per-week
- Six tastes: https://chopra.com/articles/the-6-tastes-of-ayurveda
- Dosha charts: https://www.ayurvedic-dr.com/food-guidelines-for-vata-dosha/ (also `-pitta-` and `-kapha-`)
- Chinese medicine: https://www.cmro.gov.hk/html/eng/useful_information/public_health/publication/Health_Preservation_by_Food_in_CM.html
- Fennel: https://ewwellness.com/energetics-of-food/energetics-of-fennel
- Seasons: https://pmc.ncbi.nlm.nih.gov/articles/PMC3361919/ and https://yogainternational.com/article/view/ayurvedas-guide-to-health-in-every-season
- Questionnaires: https://pubmed.ncbi.nlm.nih.gov/29089187/ and https://pmc.ncbi.nlm.nih.gov/articles/PMC3803118
- Safety: https://www.nccih.nih.gov/health/ayurvedic-medicine-in-depth
- Carrot history: https://www.ucdavis.edu/news/carrot-genome-paints-picture-domestication-could-help-improve-crops
- Wood: https://www.penguinrandomhouse.com/books/303042/the-new-whole-foods-encyclopedia-by-rebecca-wood
- Daily Dozen: https://nutritionfacts.org/daily-dozen/
- Beta-carotene and cooking: https://ods.od.nih.gov/factsheets/VitaminA-HealthProfessional/

---

## 8. Second round: creatures and living food (30 December 2026)

**Decisions**
- The scale is replaced by three creatures: vata is a wind bird, pitta a fire fox, kapha a tortoise of earth and water. In Ayurveda vata is air and space, pitta is fire and water, kapha is earth and water, so water sits with kapha.
- Logging is the center of the app. A meal comes apart into the living plants that made it.
- The counter counts **all plants** by default, as the American Gut study did. "Only vegetables" is the alternate view.
- A creature's mood depends on how many of the meal's plants stir it: a quarter makes it restless, and half makes it wide awake. It sleeps only when nothing stirs it and three quarters or more settle it. This is our design rule. It replaced an average, which called 81% of 20,000 random meals calm because one mild plant could cancel a chili.

**Added chart values** (vata / pitta / kapha; `-` settles, `0` mild, `+` stirs)

| Plant | Cooked | Raw | Note |
|---|---|---|---|
| Lettuce | | 0 - - | |
| Radish | 0 - - | + + - | corrected in section 9 |
| Tomato | + + - | + + + | corrected in section 9 |
| Black bean | + - - | | from general Ayurvedic lists; confirm against a full legume chart |
| Corn | + + - | | "okay rarely" for vata and pitta |
| Sweet pepper | + - - | | corrected in section 9 |
| Cilantro | - - - | | |
| Avocado | - - + | | |

**Chinese medicine:** secondary guides only for lettuce, tomato, cucumber, pepper, cilantro and avocado. Cilantro is the least settled: cool in some lists, warm in others.

**Checked while building the log**
- Every "It feeds you" line matches USDA FoodData Central values for that plant (https://fdc.nal.usda.gov/). Onion's quercetin and fiber: https://pmc.ncbi.nlm.nih.gov/articles/PMC10347221
- Lettuce's name and milky sap: https://herbaria.plants.ox.ac.uk/bol/plants400/Profiles/KL/Lactuca (Flora of North America calls the origin of the name unproven)
- Black bean: Lad's chart lists it for vata to avoid. Sources lean toward pitta and kapha favoring it, with some asking kapha for moderation.

**Still from general knowledge:** the carrot flowering in its second summer, onion rings as leaf bases, and the plant families.

**Sources**
- Picked vegetables keep time: https://news.rice.edu/2013/06/20/does-your-salad-know-what-time-it-is/
- Tomato sounds: https://pubmed.ncbi.nlm.nih.gov/37001499/
- Tomato origins: https://pmc.ncbi.nlm.nih.gov/articles/PMC7086179
- Lettuce: https://www.nature.com/articles/s41588-021-00831-0
- Radish heat: https://pmc.ncbi.nlm.nih.gov/articles/PMC10114928
- Cucumber tendrils: https://seas.harvard.edu/news/uncoiling-cucumbers-enigma
- Corn origins: https://pmc.ncbi.nlm.nih.gov/articles/PMC2664064 and silks: https://www.agry.purdue.edu/ext/corn/News/timeless/Silks.html
- Beans: https://link.springer.com/10.1186/s13059-017-1190-6 and nodules: https://pubs.nmsu.edu/_a/A129/
- Peppers: https://pmc.ncbi.nlm.nih.gov/articles/PMC4035960 and ripening: https://extension.msstate.edu/blog/what-the-difference-between-green-red-and-yellow-bell-peppers
- Onion tears: https://www.loc.gov/everyday-mysteries/food-and-nutrition/item/why-does-chopping-an-onion-make-you-cry/
- Cilantro: https://arxiv.org/pdf/1209.2096
- Avocado flowers: https://avocado.ucr.edu/remarkable-avocado-flower
- Elements of the doshas: https://www.takingcharge.csh.umn.edu/what-philosophy-ayurvedic-medicine

---

## 9. Third round: ten more stories (30 December 2026)

Garlic, potato, sweet potato, broccoli, kale, spinach, beet, apple, rice and ginger. Each story lists its sources in `src/data/storied.ts`, and the app shows them under "Where this comes from".

**Second chart.** Banyan Botanicals publishes full favor/avoid lists for all three doshas (https://www.banyanbotanicals.com/pages/ayurvedic-vata-pacifying-foods, also `-pitta-` and `-kapha-`). It fills gaps in the first chart and replaces these earlier labels:

| Plant | Was | Now | Why |
|---|---|---|---|
| Radish, cooked | 0 + - | 0 - - | both charts object only to raw radish for pitta |
| Tomato, cooked | + + + | + + - | kapha: cooked is favored, raw is not |
| Sweet pepper | + - 0 | + - - | listed as favored for kapha |
| Black bean | + - - | + - - | now has a named chart |

**Where the charts are finer than the app**
- Rice: labeled as white rice. Brown rice is "avoid" for pitta.
- Ginger: labeled as fresh. Dry ginger is "avoid" for pitta.
- Apple: labeled as sweet. Sour apples are "avoid" for pitta.
- Spinach: the charts disagree on raw spinach for pitta. The app follows Banyan.

**Still open**
- USDA's lookup was over its hourly limit, so these ten use NIH fact sheets and the sources named in each story. Check garlic, beet, broccoli and ginger against USDA when possible.
- Kale and frost: a university press release says cold adds sugar; a field test found only a slight rise. The story says both.
- How sweet potato reached Polynesia is argued among scholars. The story says so.

---

## 10. Fourth round: more vegetables, spices and learning notes (30 December 2026)

**Ten vegetables:** cabbage, cauliflower, celery, eggplant, zucchini, pumpkin, asparagus, peas, okra, fennel.
**Ten spices:** turmeric, black pepper, cumin, cinnamon, cardamom, clove, nutmeg, saffron, chili pepper, mustard seed.

Every story now also has a "Look closer" experiment and a kitchen note. About forty more plants without stories gained dosha labels from the Banyan charts.

**Safety notes that must stay**
- Nutmeg is poisonous in large amounts (MedlinePlus).
- Cassia cinnamon holds coumarin, a concern for the liver in large daily amounts (NCCIH).
- High-absorption turmeric supplements may harm the liver (NCCIH). The app teaches turmeric as food only.

**Where the app simplifies**
- Chili: the charts allow vata very small amounts and warn against more. The app calls it mild for vata.
- Black pepper: pitta may have small amounts. The app calls it mild for pitta.
- Unwritten fruit is labeled as sweet and ripe, dates and figs as fresh, oats as cooked.

**Not found, and the app says so:** a Chinese medicine nature for shelled peas, okra and saffron. (Zucchini, asparagus and snow peas were found later, at chinesenutrition.org.)

**From general knowledge, still to be sourced**
- Most "Look closer" experiments. Sourced ones: celery in colored water, red cabbage juice, cauliflower spirals, chili ribs, cinnamon sticks.
- Buzz pollination of eggplant, the hidden petals of a clove, turmeric turning red with baking soda, asparagus tips bending upward.
- Nutrients for cabbage, cauliflower, celery, eggplant, zucchini, okra and fennel. Recheck against USDA.
- "Pungent" for cumin and mustard seed as a Chinese medicine label comes from a single lookup page or from taste alone.
- The origin of the word mustard is likely, not settled.
- How much black pepper helps the body absorb curcumin is disputed, so the turmeric story leaves it out.

---

## 11. Fifth round: orchard, herbs and ten more vegetables (30 December 2026)

**From Codex (pull request 1):** banana, blueberry, strawberry, lemon, orange, grape, mango, pineapple, watermelon, pomegranate, basil, mint, parsley, oregano, rosemary, thyme, sage, dill, chickpeas and lentils. Each story in `orchardStories.ts` links its sources and says where charts disagree.

**Ten vegetables:** leek, daikon, artichoke, Brussels sprouts, green beans, bok choy, parsnip, turnip, chard and arugula, in `marketStories.ts`.

**Dosha labels**
- Bok choy and chard are read under "leafy greens", which both charts judge as a group. Neither is named.
- Arugula has no label. Neither chart names it, and it is far more pungent than most greens.
- Artichoke: a few lists favor it for vata. Both charts used here say to avoid it.

**Safety notes that must stay**
- Green beans and black beans must be cooked through. Raw or undercooked, they hold a lectin that causes illness (Hong Kong Centre for Food Safety, EFSA).
- Parsnip leaves and sap can burn skin in sunlight (University of Minnesota).

**Useful source:** https://chinesenutrition.org lists a nature and flavor for most vegetables. It could settle the entries that still rely on secondary lists.

**From general knowledge, still to be sourced**
- Nutrients for green beans, and nitrates in arugula.
- The daikon top being sweeter than the tip, and the parsnip's sunken crown.
- The purple of a turnip marking the part that sat in the light.
