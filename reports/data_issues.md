# Data issues we found while cleaning

Last update: 30.11.2026 (evening, after the targeted re-scrape for Q2, see section 5)

The ranking itself is one line of code (`sort_values`). Most of our time went into the cleaning, because every wrong row can end up at the top of a ranking. We found the problems below by looking at three things:

1. the top 10 and bottom 10 of every ranking, by hand
2. product names that don't fit their `product_type` (e.g. a name with "Lachs" in a ham row)
3. outliers inside one product type (price or protein way off from the median)

Lesson: `product_type` comes from keywords in the product name. That is fast, but a keyword also hits things we don't want. Getting a ranking right takes much more time than writing it.

## 1. Fixed already

| What was wrong | Why it happened | Fix |
|---|---|---|
| Aldi "Ganze Bohnen" = coffee beans, counted as beans (pulses) | keyword "bohnen" | dropped (d9338c6, 26.11.) |
| Aldi "Rösti Toast" = frozen ready meal | keyword "toast" / bread | dropped (d9338c6) |
| Aldi baked beans (in sauce) | keyword "bohnen" | dropped (d9338c6) |
| Green beans typed as pulses (real protein < 3 g) | keyword "bohnen", only the real nutrition values showed it | dropped (25.11.) |
| Protein shots, bars, ice cream, protein water, mineral water, mayo with tuna, ready meals | keyword "protein", "thon", etc. | dropped (25.11.) |
| Protein bread / wraps typed as protein food | keyword "protein" | moved to `brot` (25.11.) |

## 2. Found on 30.11., fixed in `build_products.py` the same day

The clean file went from 1617 to 1597 rows (20 dropped), and 9 rows changed their type and category. The analysis filter now leaves 940 rows instead of 958.

**20 rows that are not what their type says (all dropped)**

| Shop | Product | Typed as | Problem |
|---|---|---|---|
| Aldi | DREAMIES Knuspertaschen, Lachs | lachs | **cat treats**, got the salmon reference value (19.7 g protein / 100 g) |
| Aldi | GOURMET FINEST CUISINE Blätterteig-Minis, Lachs & Spinat | lachs | puff pastry snack |
| Aldi | GOURMET FINEST CUISINE Blätterteig-Minis, Käse & Schinken | schinken | puff pastry snack |
| Aldi | PANETTERIA Schinken-Käsegipfel | schinken | pastry |
| Lidl | Salad Box Gruyère-Schinken | schinken | ready salad |
| Migros | Lachs Gemüsepfanne | lachs | ready meal |
| Migros | Sheba Classic Soup mit Thunfisch | thunfisch | **cat soup**, found while checking the tuna |
| Migros | Vital Balance High Protein Lachs / Huhn (2 rows) | high_protein | very likely **pet food** (650 g for 6.95 CHF = 10.70 CHF/kg); the Migros page could not be opened to confirm, so this is an assumption |
| Aldi | ARGETA MSC Thunfisch | thunfisch | very likely a tuna spread (285 g = 3 x 95 g); the Aldi page does not say, so this is an assumption |
| Aldi | GOLDEN SEAFOOD Knusperfilets, Tomate-Mozzarella | mozzarella | breaded fish |
| Coop | Cuisine Orientale Feta Dip | feta | dip |
| Migros | Grünberg Feta und Tofu Gewürzzubereitung | feta | spice mix (37.5 g, 116 CHF per 100 g protein) |
| Coop, Migros | Kichererbsenmehl (2 rows) | huelsenfruechte | flour |
| Lidl | Buschbohnen, Stangenbohnen | huelsenfruechte | green beans that got the canned bean value (8.9 g protein) |
| Migros | Hari&Co Dahl Rote Linsen | huelsenfruechte | ready meal |
| Migros | Alnatura Linsen Flips | huelsenfruechte | snack |
| Migros | Freche Freunde Brezel mit Kichererbsen | huelsenfruechte | kids snack |

**9 plant products that sat in `milch` or `tierisch` (now `pflanzlich`, `vegan = True`)**

Aldi MY VAY Joghurtalternative (3 rows), Lidl vegane Joghurtalternative, Coop alpro Skyr (2 rows), Migros Alpro Skyr (2 rows) are now the new type `milchalternative`. Coop Lekka vegane Alternative zu Kräuterschinken is now `fleischersatz`.
Reason: the `vegan` flag only looked for the word "vegan" in the name. This would have broken the animal vs. plant question.
Still open: the 4 Aldi/Lidl plant yogurts still carry the dairy yogurt reference value (3.9 g protein), which is probably too high for plant yogurt.

## 3. Limits we keep and name in the report

- Lidl and Aldi show no nutrition values online, so most of their protein values are reference values per product type. The High Protein rows there use a flat 10.5 g (e.g. Lidl High Protein Mozzarella), which is probably too low.
- "MSC Alaska Seelachsfilet" (Lidl) is pollock, not salmon, but it uses the salmon value.
- Tuna: the product names almost never say "im eigenen Saft". Swiss shops write "naturel", "nature", "Wasser", "Salzwasser" or "Lake". For Lidl we opened the 9 product pages on 30.11. (section 5): 4 in oil, 2 in own juice, 2 without any liquid on the page (unknown), 1 steak. We fixed one Aldi row ("Olio") that had the water value although it is tuna in oil.
- Lidl "MSC Thunfisch Steak" is a steak, not canned tuna.
- `tofu` mixes silken tofu (5-6 g protein) with firm tofu (13-16 g).
- Pulses mix dry (19-27 g) and canned (4-9 g). The ready-to-eat ranking splits them with `protein_100g > 15`.
- Sample size per shop in the analysis: Coop 363, Migros 356, Lidl 160, Aldi 79.

## 4. Not in the analysis, but in the file

Only the four protein categories go into Q1-Q6. The vegetable, fruit and bread categories still hold things like:

- Garnier hair mask, Nivea shower gel and a XMAS ornament typed as `avocado`
- Volvic "Minze & Gurke" water typed as cucumber
- "GOLDEN SEAFOOD Schlemmerfilet" typed as apples (because of the apple variety "Golden")
- "Salat-Besteck" (salad cutlery) typed as salad

Next to our dog food joke row we now also have a cat treat "salmon" row, and nobody planned that one. It could go on the website as a second joke row.

## 5. Targeted re-scrape for the Q2 basket (30.11., evening)

Only the gaps, no full re-scrape. Aldi: 16 search words, Migros/Coop/Lidl: beef mince, meat alternatives, protein drinks. Coop with 5 s between pages.

| Source | New |
|---|---|
| `products_raw.csv` | 79 rows (Aldi 10, Coop 21, Lidl 14, Migros 34) |
| `product_pages_nutrition.csv` | 57 pages (Migros 29, Coop 28) |
| `lidl_tuna_liquid.csv` (new file) | 9 Lidl tuna pages: 4 oil, 2 own juice, 2 unknown, 1 steak |
| `products_clean.csv` | 1696 rows (Aldi 135, Coop 668, Lidl 279, Migros 614), before 1617 |

Rows per basket product and shop in `products_clean.csv` after the self-check (table saved by the script in `reports/q2_basket_check.csv`):

| Basket product | Aldi | Coop | Lidl | Migros |
|---|---|---|---|---|
| Huehnchenbrustfilet | 3 | 13 | 6 | 8 |
| Magerquark | **2** | 6 | 3 | 5 |
| Skyr | 3 | 23 | 5 | 8 |
| Thunfisch naturel | 3 | 5 | **2** | 7 |
| Huettenkaese | **1** | 12 | **2** | 9 |
| Tofu | 4 | 17 | 3 | 19 |
| Rinderhack | 5 | 7 | 8 | 10 |
| Fleischalternative | 6 | 15 | **0** | 10 |
| Proteinshake | **0** | 18 | 6 | 9 |
| Gefluegel-Aufschnitt (turkey + poultry cold cuts) | 3 | 17 | 5 | 10 |
| Gruyere (Stueck) | **2** | 17 | 6 | 16 |
| Eier Freiland 10er | **1** | **2** | **2** | 4 |

Bold = under 3. Eggs 10er including organic free range: Aldi 1, Coop 4, Lidl 3, Migros 4. Aldi has 1 turkey ham and 2 poultry cold cuts, so 3 together.

**Self-check 30.11. (after Felix asked): what we corrected in the basket counts**
The first version of the table was too optimistic, some rows were counted with the wrong product. We checked every row name by hand and changed `basket()` in `build_products.py` (the product types in the clean file stay the same, only `basket_item` changes):
- Fleischalternative: Migros "Tempeh Nature" is out (Felix said no tofu/tempeh). Cold cut alternatives (Coop "Aufschnitt Peperoni", "Kräuterschinken") are out too.
- Proteinshake: only single serve drinks up to 600 g. The 1 l cartons (milk and soy "High Protein" at Coop, Lidl, Migros, Alpro, V-Love) are out, they are drinks for the fridge and not shakes. The Aldi CRANE milk has no pack size, so it is out as well. This is a decision, with the cartons the counts would be Aldi 1 / Coop 20 / Lidl 8 / Migros 12.
- Cold cuts: first we split turkey ("Truten" in the name) and poultry cold cuts (Coop and Migros "Pouletbrust hauchdünn", "Poulet Pastrami", Don Pollo Poulet). With the split, Aldi had only 1 turkey product (Trutenbrustschinken Paprika, 39 CHF/kg) and Lidl won the basket. Felix decided to merge both into one basket product `Gefluegel-Aufschnitt` (turkey + poultry cold cuts), because the shops sell both in the same shelf. The Aldi cold cut price is now 10.45 CHF/kg (median of 3 rows) and Aldi wins the basket. Lidl "Poulet-/ Trutenbrust" (mixed label) is in as well.
- Gruyère: Lidl "Le Gruyère & Vacherin Fribourg." (two cheeses in one pack) and Aldi "Schweizer Käsespezialität, Gruyère" (no AOP, no pack size) are out.
- Tofu: ready meals are out (burger, tempura, piccata, curry, teriyaki, brochettes, panko, bites, cubes, crunchy tofu), 8 at Migros and 6 at Coop.
- Rinderhack: Hacksteak and Hamburger patties are out (Coop 1, Migros 4), they stay in the type `rinderhack`.
- Thunfisch: Aldi "RIO MARE Thunfisch MSC, Naturale" was "unknown" because the word "naturale" was not in the rule, now it is water (Aldi 2 -> 3).

**Under 3 and why**
- Aldi: Magerquark (2), Hüttenkäse (1) and Proteinshake (0) are just not in the online assortment (searches checked). Turkey cold cut 1 (+2 poultry), Gruyère 2, eggs 1. Aldi has no plain skyr, only 3 with fruit.
- Lidl: 0 meat alternatives online (Vemondo = tofu, drinks, spreads). Thunfisch naturel: only 2 are "in eigenem Saft", 2 more have no liquid on the page.
- Eggs 10er: the strict count (housing = freiland, pack = 10) is low for Aldi, Coop and Lidl. Aldi "Eier Bodenhaltung" and "BIO Eier 660 g" have no pack size (egg_count unknown), 4 Migros rows say "1 Stück" (unknown).
- Skyr with "nat" in the name (plain): Coop 6, Lidl 2, Migros 2, Aldi 0. The row count above includes fruit skyr, so for a plain skyr comparison Aldi and Lidl are too thin.

**Second cleaning (same day)**
- Huehnchenbrustfilet: only plain breast now. Strips, cubes, schnitzel, skewers, "Spitzen", medallions and seasoned or marinated breast are out (Aldi 9 -> 3, Coop 22 -> 13, Lidl 14 -> 6, Migros 16 -> 8).
- Huettenkaese: flavoured ones (Schnittlauch, Kräuter ...) are out, Lidl 3 -> 2.
- Product names: the Migros promo prefix ("statt 3.– 3 Franken, ...") was not removed for 9 rows, because the scraped text has non-breaking spaces and one price is written "3.–". The regex in `build_products.py` uses `\s` now, 0 rows with "statt" left in the names.

**Promo rows (important for Q2)**
Q1 uses only normal prices (`promo == False`). The same filter on the basket changes the counts a lot, because Coop flags many Skyr and Fleischalternative rows as promo (Coop has 62 promo rows, 19 of them Skyr). Rows with normal price only (Aldi/Coop/Lidl/Migros):

| Basket product | Aldi | Coop | Lidl | Migros |
|---|---|---|---|---|
| Eier Freiland 10er | 1 | 2 | 2 | 4 |
| Fleischalternative | 6 | 6 | 0 | 10 |
| Gruyere (Stueck) | 2 | 17 | 6 | 15 |
| Huehnchenbrustfilet | 3 | 13 | 5 | 8 |
| Huettenkaese | 1 | 12 | 2 | 8 |
| Magerquark | 2 | 6 | 3 | 5 |
| Proteinshake | 0 | 18 | 6 | 9 |
| Rinderhack | 5 | 6 | 7 | 10 |
| Skyr | 3 | **4** | 5 | 8 |
| Thunfisch naturel | **1** | 5 | 2 | 7 |
| Tofu | 2 | 17 | 3 | 19 |
| Gefluegel-Aufschnitt | 3 | 17 | 5 | 10 |

(Aldi Tofu 4 -> 2 and Aldi Thunfisch naturel 3 -> 1 because the other Aldi rows are promo. Counts for the Q2 notebook `notebooks/q2_basket.ipynb`, which also has a check with promo prices.)

**Not checked row by row, only looked at**
- Gefluegel-Aufschnitt Aldi: 3 rows (2 poultry at 10.45 CHF/kg, 1 turkey ham at 39.08 CHF/kg), the median is the poultry price. Whoever wins the basket depends on this choice, see `claude/q2-ergebnis.md`.

**Protein values**
- Proteinshake Lidl (8 rows, 6 of them in the basket) and Aldi (1 row, not in the basket): no nutrition online and no Open Food Facts match. We do not use a reference value, the protein value stays empty (`nutrition_source` = "unknown"). They count in the table above, but not in a protein-per-franc ranking.
- Proteinshake Coop 20 / Migros 10 rows have page values (5-9.2 g per 100 ml, most of them 8 g). 2 Migros rows use the reference value (7.6 g).
- Rinderhack: Aldi (5) and Lidl (8) use the reference value 19.1 g (mean of 15 Migros/Coop pages). Migros counter items (price per 100 g) mostly have no nutrition page: 8 of the 14 rows in the type have page values. One Coop page shows 24 g (Naturaplan Bio, 300 g), the other beef mince pages show 16-20 g.
- Fleischalternative Aldi (6) uses the reference value 21.3 g, Migros and 15 of 17 Coop rows in the type have page values. Migros values are 14-24 g, Coop 4.7-28 g.

**Changes in `build_products.py`**
- New types `rinderhack` and `proteinshake`, own exclude lists (the global list has words like drink, shake, gehackt). Powders, protein water and shots are out. "Hackfleisch gemischt" (beef + pork) is not typed.
- Type rinderhack includes Hacksteak and Hamburger patties (the Migros ones are 100 g counter prices), but the basket does not.
- "geflügel" in the cold cut rule: Aldi "Geflügel Aufschnitt" is now `poulet_aufschnitt`, the Lyoner variant stays out (sausage). For the basket we count turkey ("Truten" in the name) and poultry cold cuts in two separate rows. At Aldi that is 1 turkey ham + 2 poultry cold cuts.
- Gruyère / Emmentaler: new column `kaese_form`. Only `stueck` stays `gruyere` / `emmentaler`, the rest are `_schmelz`, `_reib`, `_scheiben`, `_wuerfel` types. Grated, sliced and cubed use the hard cheese value, processed cheese has no reference value (protein empty unless the shop page has one). "Meringues de la Gruyère" is dropped.
- Eggs: new columns `haltung` (freiland, bio, boden, unbekannt), `egg_count`, `price_per_egg`.
- Tuna: new column `tuna_liquid`. The word "saft" was in the global exclude list, so all "im eigenen Saft" tuna were dropped before, now they are in (Lidl +2). Lidl oil tuna now gets the oil reference value (before: water value).
- `date_collected` now comes from the raw file (new rows 30.11.).
- New column `basket_item` and the check table at the end of the script.

**Limits we still have**
- 3 Coop drink pages show the nutrition per "100 g", the others per "100 ml". We take the values as they are (density about 1).
- Migros/Coop counter items with "100 g" are a price per 100 g, so `package_g` = 100 (good for price per kg, wrong for Q7).
- Aldi "Schweizer Käsespezialität, Gruyère" has no pack size (price per kg empty).
- Sample size per shop in the Q1 notebook filter (protein categories, no joke, no promo, protein and price known): 1024 in total, Coop 389, Migros 382, Lidl 166, Aldi 87 (before this update: 958, Coop 363, Migros 356, Lidl 160, Aldi 79)

## 6. kJ instead of kcal (1.12.)
- 7 Migros product pages show kJ in the kcal field, so `kcal_100g` was about 4x too high: Ömür Hirtenkäse, Gazi Hirtenkäse, Alpro Skyr Alternative (2), Alnatura Tofu Nature, Seidentofu, Räuchertofu.
- How we found it: `kcal_100g` divided by `4*protein + 4*carbs + 9*fat` is 4.1 to 4.7 for these rows. All other rows are below 2.
- Fix in `build_products.py`: if `kcal_100g` is more than 3.5x the macro value, we divide by 4.184 (1 kcal = 4.184 kJ).
- Effect: only `kcal_100g` and `protein_kcal_share` change, in exactly these 7 rows (for example Alnatura Tofu Nature 571 -> 136 kcal, share 0.105 -> 0.441). Prices and all other columns are unchanged.

## 7. Tofu ready meals (1.12.)
- 14 rows of type `tofu` are ready meals or processed snacks (burger, curry, teriyaki, tempura, piccata, brochettes, panko, bites, cubes, crunchy). The Q2 basket skipped them already, but they were still in the file.
- Fix in `build_products.py`: same word list, these rows are dropped now (1696 -> 1682 rows). All other rows are unchanged, the Q2 result is the same.
- Side effect for Q1: `best_per_type` can pick another row when two products have exactly the same `chf_per_100g_protein` (light_mozzarella, poulet_aufschnitt, milchalternative), because `sort_values` does not guarantee the order of ties.
