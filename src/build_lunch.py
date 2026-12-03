# build_lunch.py
# what this does (in short):
# Q4 "Build Your Lunch" needs two more layers next to the protein source:
#   carb layer      = bread / rolls / wraps / toast / knäckebrot (one lunch portion)
#   fruit/veg layer = ONE piece of fruit or veg (apple, banana, cucumber, ...)
# The protein layer comes from products_clean.csv (see the Q4 notebook).
# We start again from the raw scrape (data/raw/products_raw.csv) because build_products.py
# throws away most of the bakery (words like "croissant", "sandwich", "brötchen" are not
# in its bread rule) and it has no price per piece for fruit and veg.
# Output: data/processed/lunch_carbs.csv and data/processed/lunch_fruitveg.csv
#
# nutrition_source says where the numbers come from:
#   BLV           = Swiss nutrition table, same references as build_products.py
#   lidl.at       = value printed on a Lidl Austria product page (used as proxy for similar products)
#   product page  = value from our own scrape of the migros.ch / coop.ch page (product_pages_nutrition.csv)
#   rewe.de       = same brand sold in Germany, value from the rewe.de product page
#   ai_estimate   = typical value for this kind of product, estimated by AI, NOT measured
import os
import re
import numpy as np
import pandas as pd

RAW = 'data/raw/products_raw.csv'
OUT_DIR = 'data/processed'

raw = pd.read_csv(RAW).drop_duplicates(['store', 'url']).copy()
raw['price_chf'] = pd.to_numeric(raw['price_chf'], errors='coerce')
raw['name'] = raw['product'].str.strip()
low = raw['name'].str.lower()


# ---------------------------------------------------------------- size parsing
def parse_size(text):
    """size text -> (total grams, number of pieces, grams per piece); None if unknown"""
    if not isinstance(text, str):
        return None, None, None
    t = text.lower().replace(',', '.')
    m = re.search(r'(\d+)\s*x\s*(\d+(?:\.\d+)?)\s*g', t)          # "12x42g"
    if m:
        n, g = int(m.group(1)), float(m.group(2))
        return n * g, n, g
    m = re.search(r'(\d+(?:\.\d+)?)\s*kg', t)
    if m:
        return float(m.group(1)) * 1000, None, None
    m = re.search(r'(\d+(?:\.\d+)?)\s*g\b', t)
    if m:
        return float(m.group(1)), None, None
    return None, None, None


def pieces_from_name(name):
    """'6er-Packung', '6 Stück', '4 Stück' in the product name"""
    m = re.search(r'(\d+)\s*x\s*\d+\s*g|(\d+)\s*er[- ]?packung|(\d+)\s*(?:stück|tortillas|wraps?)\b|(\d+)er\b', name.lower())
    if m:
        n = int([g for g in m.groups() if g][0])
        return n if n <= 30 else None                   # "Bio 365 Wraps" is a brand, not 365 pieces
    return None


sizes = raw['size_text'].map(parse_size)
raw['pack_g'] = [s[0] for s in sizes]
raw['n_pieces'] = [s[1] for s in sizes]
raw['piece_g'] = [s[2] for s in sizes]
raw['n_pieces'] = raw['n_pieces'].fillna(raw['name'].map(pieces_from_name))
raw['piece_g'] = raw['piece_g'].fillna(raw['pack_g'] / raw['n_pieces'])

# =============================================================== CARB LAYER
INCLUDE = (r'brot|brötli|brötchen|weckerl|toast|baguette|wrap|tortilla|laugen|brezel|knäcke|fladen|'
           r'ciabatta|focaccia|bürli|semmel|weggli|zopf|pita|brioche')
# sweet, snack, kids, needs baking/cooking, ready-made filled sandwiches/wraps, not food at all
EXCLUDE = (r'schoggi|schoko|nougat|marzipan|honig|aprikose|pistazi|kakao|vanille|zimt|magenbrot|mandel|'
           r'rosinen|sultan|frücht|feigen|nuss|marroni|süss|confi|butterbrezel|waffel|'
           r'aufback|backmischung|mischung|chips|rösti|aufstrich|burger|hot dog|hamburger|'
           r'glutenfrei|gluten free|schär|pizz|salat|snack|toaster|toasty|lip |taupe|beige|'
           r'ab 3 jahren|ab 36|freche|pausenfreund|kids|chio|schmelzkäse|farcitoast|toastauflage|'
           r'azyme|ovomaltine|daily|gefüllt|sandwich laugen|mini sandwich|sushi|kartoffeln|'
           r'tortilla aus|zwiebeln|ohne rand|crustless|sandwich-toast mit|croissant|gipfeli|donut|bagel|'
           r'ditsch|brötchen-mix|knäcke|frischback|mini baguette|wrap thon|wrap poulet|milchbrötchen|milch-brötchen|brioche')
carb = raw[low.str.contains(INCLUDE) & ~low.str.contains(EXCLUDE)].copy()
# not a lunch carb at all: no price, no size
carb = carb[carb['price_chf'].notna() & carb['pack_g'].notna()].copy()
# lidl "Tortilla" (chef select, with onions / bacon) is a spanish omelette, not a wrap
carb = carb[carb['name'] != 'Tortilla'].copy()
# lidl high protein brötli + wraps: no value on lidl.ch, lidl.de or lidl.at -> out (Felix 02.12.)
carb = carb[~((carb['store'] == 'lidl') & carb['name'].str.lower().str.contains('protein'))].copy()
# big Laugen multipacks without a piece count (e.g. 868 g Laugenbrezel) are frozen bake-off -> out
carb = carb[~(carb['name'].str.lower().str.contains('laugen|brezel') & (carb['pack_g'] > 220) & carb['n_pieces'].isna())].copy()

# default piece weights when the shop does not tell us the number of pieces (assumption!)
DEFAULT_PIECE_G = [(r'mini.*(wrap|tortilla)', 40), (r'wrap|tortilla', 60), (r'laugen|brezel|gipfeli', 90),
                   (r'brötli|brötchen|weckerl|semmel|bürli|weggli|baguette', 70)]


def portion(row):
    """lunch portion in grams + the rule we used (<= 220 g, see Q4 discussion)"""
    n = row['name'].lower()
    pack, k, pg = row['pack_g'], row['n_pieces'], row['piece_g']
    if re.search(r'knäcke', n):                         # knäckebrot: we eat about 100 g, rest stays in the pack
        return 100.0, 'assumed_100g_knaecke'
    if re.search(r'laugen|brezel', n) and pack <= 100:  # small laugen item -> people eat 2 (Felix)
        return 2 * pack, 'buy_2_items'
    if re.search(r'laugen|brezel', n) and pack <= 150 and pd.isna(k):  # one big laugen item -> just 1
        return pack, 'single_item'
    if re.search(r'baguette', n) and pack <= 200 and pd.isna(k):  # one small baguette -> we eat it all
        return pack, 'whole_baguette'
    if pack < 80 and re.search(r'brötli|brötchen|semmel|weggli|bürli|weckerl', n):  # small roll -> 2 (Felix)
        return 2 * pack, 'buy_2_items'
    if pack <= 120:                                     # a single item (pretzel, roll, ...)
        return pack, 'single_item'
    is_loaf = re.search(r'brot', n) and not re.search(r'fladen|knäcke|brötchen|brötli', n)
    if is_loaf and pack > 120:                          # bread loaf
        if re.search(r'scheiben|schnitt|geschnitten|toast', n):
            return 100.0, 'assumed_100g_slices'         # pre-sliced: about 3 slices
        return np.nan, 'whole_loaf_out'                 # whole loaf makes no sense for one lunch
    if k and pg and not np.isnan(pg):                   # pack says how many pieces: take 2
        take = 3 if pg < 50 else (2 if pg <= 110 else 1)   # mini tortillas are tiny -> 3
        return take * pg, f'{take}_of_{int(k)}_pieces'
    for rx, g in DEFAULT_PIECE_G:                       # pieces unknown -> assume a weight
        if re.search(rx, n):
            return 2 * g, 'assumed_2_pieces'
    if pack <= 220:
        return pack, 'whole_pack'
    return 100.0, 'assumed_100g_slices'                 # toast, focaccia, other big packs


carb[['portion_g', 'portion_rule']] = carb.apply(lambda r: pd.Series(portion(r)), axis=1)
carb = carb[carb['portion_g'].notna()].copy()
carb['portion_price_chf'] = carb['price_chf'] / carb['pack_g'] * carb['portion_g']

# nutrition per 100 g: (regex, kcal, protein, fat, carbs, source) - first match wins
BLV_WHITE = (242, 8.5, 0.8, 48.9)       # same references as build_products.py
BLV_WHOLE = (213, 8.6, 1.3, 38.3)
BLV_PLAIN = (234, 9.5, 1.2, 44.3)
NUTRI = [
    # lidl.at product pages (Austria, per 100 g, 02.12.2026). Same kind of product in other shops = proxy
    (r'laugen.*käse|käse.*laugen', 269, 10.0, 4.3, 46.0, 'lidl.at Käse-Laugenstangerl'),
    (r'laugenstange', 270, 9.1, 3.5, 49.0, 'lidl.at Laugenstange'),
    (r'laugenknopf|laugenknoten', 275, 8.7, 3.7, 50.0, 'lidl.at Laugenknoten'),
    (r'laugenbrezel|brezel', 286, 9.4, 4.4, 50.0, 'lidl.at Laugenbrezel'),
    (r'laugendreieck|laugenecke', 392, 9.9, 21.0, 40.0, 'lidl.at Laugenecke mit Saaten (proxy)'),
    (r'ciabatta', 248, 7.6, 0.8, 51.0, 'lidl.at Ciabatta'),
    (r'baguette', 278, 8.7, 1.0, 57.0, 'lidl.at Baguette 250 g'),
    (r'more protein wraps', 319, 18.0, 8.7, 39.0, 'rewe.de More Protein Wraps (same brand, DE)'),
    (r'butter ?toast|toast butter', 280, 8.0, 5.0, 48.0, 'ai_estimate'),
    (r'kürbiskern', 333, 13.0, 10.0, 46.0, 'lidl.at Kürbiskernweckerl (proxy)'),
    (r'knäcke', 330, 10.0, 1.5, 63.0, 'ai_estimate'),
    (r'tortilla|wrap', 310, 8.5, 7.0, 52.0, 'ai_estimate'),
    (r'brioche|milch|zopf|butterweggli', 320, 9.0, 9.0, 50.0, 'ai_estimate'),
    (r'laugen.*käse|käse.*laugen', 320, 11.0, 12.0, 40.0, 'ai_estimate'),
    (r'croissant|gipfeli', 370, 9.0, 20.0, 40.0, 'ai_estimate'),
    (r'focaccia', 270, 7.0, 9.0, 40.0, 'ai_estimate'),
    (r'laugen|brezel', 280, 9.0, 4.0, 52.0, 'ai_estimate'),
    (r'knoblauch|kräuter', 300, 8.0, 12.0, 40.0, 'ai_estimate'),
]


def nutrition(name):
    n = name.lower()
    for rx, k, p, f, c, src in NUTRI:
        if re.search(rx, n):
            return pd.Series([k, p, f, c, src])
    if re.search(r'vollkorn|graham', n):
        return pd.Series([*BLV_WHOLE, 'BLV Vollkornbrot'])
    if re.search(r'toast|weiss|baguette|weggli|brötli|brötchen|semmel|bürli|ciabatta|pita|fladen', n):
        return pd.Series([*BLV_WHITE, 'BLV Weissbrot'])
    return pd.Series([*BLV_PLAIN, 'BLV Brot'])


carb[['kcal_100g', 'protein_100g', 'fat_100g', 'carbs_100g', 'nutrition_source']] = carb['name'].apply(nutrition)
# if we scraped the real product page, this beats every estimate
pages = pd.read_csv('data/raw/product_pages_nutrition.csv').drop_duplicates('url').set_index('url')
has_page = carb['url'].isin(pages.index)
for col in ['kcal_100g', 'protein_100g', 'fat_100g', 'carbs_100g']:
    carb.loc[has_page, col] = carb.loc[has_page, 'url'].map(pages[col])
carb.loc[has_page, 'nutrition_source'] = 'product page (' + carb.loc[has_page, 'store'] + '.ch)'
# any protein bread still without a real value -> out, a guess is too weak (Felix 02.12.)
carb = carb[~(carb['name'].str.lower().str.contains('protein') & carb['nutrition_source'].str.startswith('ai_estimate'))].copy()
# lidl.at values used for another shop's similar product = proxy
proxy = (carb['store'] != 'lidl') & carb['nutrition_source'].str.startswith('lidl.at') & ~carb['nutrition_source'].str.endswith('(proxy)')
carb.loc[proxy, 'nutrition_source'] = carb.loc[proxy, 'nutrition_source'] + ' (proxy)'
for col in ['kcal', 'protein', 'fat', 'carbs']:
    carb[f'{col}_portion'] = carb[f'{col}_100g'] * carb['portion_g'] / 100
carb['layer'] = 'carb'
carb_cols = ['store', 'name', 'price_chf', 'size_text', 'pack_g', 'portion_g', 'portion_rule',
             'portion_price_chf', 'kcal_portion', 'protein_portion', 'fat_portion', 'carbs_portion',
             'nutrition_source', 'layer', 'url']
carb = carb[carb_cols].drop_duplicates(['store', 'name', 'price_chf', 'size_text'])
# Felix 02.12.: Lidl 'Baguette' 0.99 is really 'Chef Select Baguette Kräuter/Knoblauch' (lidl.ch, art. 55851):
# a herb-garlic baguette for the oven + our nutrition came from a plain baguette -> out
carb = carb[carb['url'] != 'https://sortiment.lidl.ch/de/catalog/product/view/id/13508/s/baguette-0055851/category/2/']

# =============================================================== FRUIT / VEG LAYER
# one piece = how much we assume per lunch (grams) + how much one shop "piece" weighs
# (for items sold per Stück). Assumptions, not measured. edible = share we eat (avocado stone, skin)
FV = {
    #           name regex,                              portion_g, whole_piece_g, edible, kcal, P, F, C
    'apple':    (r'^(äpfel|apfel)\b',                      180, 180, 1.0, 52, 0.3, 0.2, 13.8),
    'banana':   (r'^(baby )?bananen?\b',                   120, 180, 1.0, 89, 1.1, 0.3, 22.8),
    'cucumber': (r'^(snack |mini )?(salat)?gurken?\b',                    150, 300, 1.0, 15, 0.7, 0.1, 3.6),
    'tomato':   (r'^(rispen|roma|cherry|dattel|cocktail|peretti|monte rosa|aromatico|fleisch)?-?tomaten\b', 150, 150, 1.0, 18, 0.9, 0.2, 3.9),
    'carrot':   (r'^(karotten|rüebli)\b',                  100, 100, 1.0, 41, 0.9, 0.2, 9.6),
    'pepper':   (r'^(snack )?(spitz)?(peperoni|paprika)\b',                 120, 150, 1.0, 31, 1.0, 0.3, 6.0),
    # scraped 02.12. (Felix wants more fruit), values = typical raw fruit (ai_estimate)
    'pear':     (r'^(saison)?birnen?\b',                   180, 180, 1.0, 57, 0.4, 0.1, 15.2),
    'radish':   (r'^(snack )?radieschen\b',                125, 125, 1.0, 16, 0.7, 0.1, 3.4),
    'kiwi':     (r'^kiwi\b',                               90, 90, 1.0, 61, 1.1, 0.5, 14.7),
    'kaki':     (r'^kaki\b',                               200, 200, 1.0, 70, 0.6, 0.2, 18.6),
    # berries: one small box (max 250 g) = one portion, see below
    'raspberry': (r'^himbeeren\b',                         125, 125, 1.0, 52, 1.2, 0.7, 11.9),
    'blueberry': (r'^heidelbeeren\b',                      125, 125, 1.0, 57, 0.7, 0.3, 14.5),
    'strawberry': (r'^erdbeeren\b',                        125, 125, 1.0, 32, 0.7, 0.3, 7.7),
}
BERRIES = ['raspberry', 'blueberry', 'strawberry']
FV_BAD = (r'scharf|platanos|banane mini|saft|mus\b|chips|quark|hipp|riegel|gewürz|essig|geröstet|püree|ketchup|gehackt|passiert|'
          r'getrock|geschält|geraffelt|scheiben|erbsen|sellerie|yoom|piquant|padron|mild|öl\b|ungereift')
# remove shop prefixes so the name rule can start at the product word
stripped = low.str.replace(
    r'^(regionaler preis |statt [\d.]+ [^,]*, |migros |m-budget |m-classic |bio |naturaplan |prix garantie |'
    r'fairtrade |schweizer |swiss |tafelobst |aus der region |extra |zespri |rote |nashi )+', '', regex=True)


def fv_price_per_piece(row, portion_g, whole_g):
    """CHF for one lunch piece. Handles kg, g, 'Stück', '6 Stück', '2Stk.'"""
    price, size = row['price_chf'], str(row['size_text']).lower().replace(',', '.')
    if np.isnan(price):
        return np.nan, 'no_price'
    m = re.search(r'(\d+)\s*(?:stück|stk|st)\b', size)                 # "6 Stück", "2Stk.", "2ST"
    if m:
        per_piece = price / int(m.group(1))
        return per_piece * portion_g / whole_g, 'per_piece'
    if re.fullmatch(r'\s*(1\s*)?(stück|stk\.?|st)\s*', size):         # one piece
        return price * portion_g / whole_g, 'per_piece'
    g = parse_size(size)[0]
    if g is None and re.fullmatch(r'\s*kg\s*', size):                  # "kg" = price per kg
        g = 1000
    if g:
        buy_g = whole_g if row.get('buy_whole', False) else portion_g   # banana: we pay for the peel too
        return price / g * buy_g, 'per_kg'
    return np.nan, 'no_size'


rows = []
for typ, (rx, portion_g, whole_g, edible, kcal, p, f, c) in FV.items():
    m = raw[stripped.str.contains(rx) & ~stripped.str.contains(FV_BAD)].copy()
    m['buy_whole'] = True                               # you pay the whole piece (banana with peel, whole cucumber)
    p_eat = whole_g                                     # per piece: we buy one whole piece
    res = m.apply(lambda r: fv_price_per_piece(r, p_eat, whole_g), axis=1)
    m['piece_price_chf'] = [x[0] for x in res]
    m['price_basis'] = [x[1] for x in res]
    m['fv_type'], m['portion_g'] = typ, portion_g
    m['kcal_portion'], m['protein_portion'] = kcal * portion_g * edible / 100, p * portion_g * edible / 100
    m['fat_portion'], m['carbs_portion'] = f * portion_g * edible / 100, c * portion_g * edible / 100
    m['nutrition_source'] = 'ai_estimate (typical raw value, not measured)'
    m['price_source'] = 'scraped'
    rows.append(m)
fv = pd.concat(rows)
fv = fv[fv['piece_price_chf'].notna()]
# veg: nobody buys 1.5 kg carrots for one lunch -> only single pieces or small packs (max 500 g, Felix)
fv_pack_g = fv['size_text'].map(lambda t: parse_size(t)[0])
kg_price = fv['size_text'].astype(str).str.strip().str.lower().isin(['kg', '1 kg', '1kg', '1000g'])
big_veg = fv['fv_type'].isin(['carrot', 'cucumber', 'tomato', 'pepper']) & (fv_pack_g > 500) & ~kg_price
fv = fv[~big_veg]
# only loose (kg price) or single pieces, no bags / boxes / multi-packs (Felix 02.12.)
# -> kg price x weight of one whole piece = what you pay at the till
LOOSE = ['stück', '1 stück', '1 stk.', 'kg', '1 kg', '1kg', '1000g']
# exception: berries in a small box (max 250 g, see below) are ok, you eat the whole box (Felix)
is_loose = fv['size_text'].astype(str).str.strip().str.lower().isin(LOOSE)
is_box = fv['fv_type'].isin(BERRIES) | fv['name'].str.lower().str.contains('snack|popits')
fv = fv[is_loose | is_box].copy()
# berries: you buy one box and eat it -> portion = the whole box, max 250 g (bigger boxes out)
berry = fv['fv_type'].isin(BERRIES) | fv['name'].str.lower().str.contains('snack|popits')
box_size = fv['size_text'].map(lambda t: parse_size(t)[0])
fv = fv[~(berry & ~(box_size <= 250))].copy()
berry = fv['fv_type'].isin(BERRIES) | fv['name'].str.lower().str.contains('snack|popits')
box_g = fv['size_text'].map(lambda t: parse_size(t)[0])
for col in ['kcal_portion', 'protein_portion', 'fat_portion', 'carbs_portion']:
    fv.loc[berry, col] = fv.loc[berry, col] / fv.loc[berry, 'portion_g'] * box_g[berry]
fv.loc[berry, 'portion_g'] = box_g[berry]
fv.loc[berry, 'piece_price_chf'] = fv.loc[berry, 'price_chf']
fv.loc[berry, 'price_basis'] = 'whole_box'

# Aldi has no fresh fruit/veg in our scrape -> estimate with the Lidl price (also a discounter)
lidl_fv = fv[fv['store'] == 'lidl'].copy()
aldi_fv = lidl_fv.copy()
aldi_fv['store'] = 'aldi'
aldi_fv['price_source'] = 'estimate (Lidl price)'
aldi_fv['url'] = np.nan
fv = pd.concat([fv, aldi_fv])
fv['layer'] = 'fruitveg'
fv_cols = ['store', 'fv_type', 'name', 'price_chf', 'size_text', 'price_basis', 'portion_g', 'piece_price_chf',
           'kcal_portion', 'protein_portion', 'fat_portion', 'carbs_portion', 'nutrition_source',
           'price_source', 'layer', 'url']
fv = fv[fv_cols].drop_duplicates(['store', 'fv_type', 'name', 'price_chf', 'size_text'])
# products we take out by hand (Felix 02.12., prof review M5/M6):
# - Migros Banane 1.20/kg: far cheaper than all other Migros bananas (2.50-3.50) -> probably a reading error or sale
# - Coop Prix Garantie Kiwi + Karotten 1000g: sold as a 1 kg bag, at the till you pay the whole bag (not loose)
FV_DROP_URLS = ['https://www.migros.ch/de/product/264200701000',
                'https://www.coop.ch/de/p/3525117',
                'https://www.coop.ch/de/p/7544695']
fv = fv[~fv['url'].isin(FV_DROP_URLS)]
# Felix 02.12.: carrots and kiwis in a 1 kg bag/tray are not loose -> you pay the whole bag at the till
# (all carrots in our data are 1 kg bags, so carrots are out; single kiwis 'Stück' stay)
bag = ((fv['fv_type'] == 'carrot') | (fv['fv_type'] == 'kiwi')) & (fv['price_basis'] == 'per_kg')
fv = fv[~bag]
# Felix 02.12.: Lidl kaki 1.69/kg could not be confirmed (page gone), Coop 2.50/kg, Migros 4.50/kg -> outlier, out
# (Aldi has a copy of the Lidl fruit rows, so it goes there too)
fv = fv[~(fv['store'].isin(['lidl', 'aldi']) & (fv['fv_type'] == 'kaki') & (fv['price_basis'] == 'per_kg'))]

# =============================================================== PROTEIN LAYER
# a lunch = bread + ONE topping (belag) + ONE protein side + one fruit/veg
# -> the protein comes from 2 sources, so we don't need a huge pack of ham (too much, too expensive)
# goal for the whole lunch: 25 g protein or more (Felix 02.12.)
# portion = the whole pack, you buy it and eat it (exceptions: tofu, eggs)
prod = pd.read_csv('data/processed/products_clean.csv')
prod = prod[prod['joke'] != True].copy()
n = prod['product'].str.lower()
typ = prod['product_type']
g = prod['package_g']


def fix_values(mask, kcal, protein, fat, carbs, source):
    """overwrite the nutrition of some rows with better values"""
    prod.loc[mask, ['kcal_100g', 'protein_100g', 'fat_100g', 'carbs_100g']] = [kcal, protein, fat, carbs]
    prod.loc[mask, 'nutrition_source'] = source


# no real page value -> we take ONE real reference product that is the same kind of food (Felix 02.12.)
# (no medians, no means) and mark it as estimated: "proxy: <product> (<shop> page)"
pages = prod[prod['nutrition_source'] == 'product_page']


def use_reference(mask, store, product):
    ref = pages[(pages['store'] == store) & (pages['product'] == product)].iloc[0]
    fix_values(mask, ref['kcal_100g'], ref['protein_100g'], ref['fat_100g'], ref['carbs_100g'],
               f'proxy: {product} ({store} page)')


# real values (shop page or open food facts with barcode) stay untouched
no_page = ~(prod['nutrition_source'] == 'product_page') & ~prod['nutrition_source'].str.startswith('openfoodfacts')
ham = (typ == 'schinken') & no_page
REFERENCES = [
    # dried / raw ham -> a dried ham, cooked ham -> a cooked ham
    (ham & n.str.contains('serrano|parma|crudo'), 'coop', 'Citterio Parma Schinken'),
    (ham & n.str.contains('landrauch'), 'migros', 'M-Budget Landrauchschinken'),
    (ham & n.str.contains('schweizer rohschinken'), 'migros', 'M-Budget Rohschinken'),
    (ham & n.str.contains('roh|salsiz'), 'migros', 'Rohschinken Anschnitte'),
    (ham, 'migros', 'Del Maître Hinterschinken'),                     # everything else = cooked ham
    ((typ == 'high_protein') & n.str.contains('mozzarella') & no_page, 'migros', 'Migros High Protein Mozzarella'),
    ((typ == 'high_protein') & n.str.contains('pudding') & no_page, 'migros', 'Migros High Protein Pudding Vanille, laktosefrei'),
    ((typ == 'skyr') & n.str.contains('isey') & no_page, 'coop', 'Isey Skyr Heidelbeere & Himbeere lactosefrei'),
    ((typ == 'skyr') & no_page, 'coop', 'Skyr Himbeere'),                # lidl fruit skyr -> a fruit skyr
    (n.str.contains('emmi energy milk') & n.str.contains('matcha') & no_page, 'coop', 'Emmi Energy Milk High Protein Collagen Matcha'),
    (n.str.contains('emmi energy milk') & no_page, 'coop', 'Emmi Energy Milk High Protein Vanille'),
]
done = pd.Series(False, index=prod.index)
for mask, store, product in REFERENCES:
    use_reference(mask & ~done, store, product)
    done = done | mask

# fat in the name ("Prosciutto Cotto 2% Fett") beats a reference value
fat_in_name = n.str.extract(r'(\d+(?:[.,]\d+)?)\s*%\s*fett')[0].str.replace(',', '.').astype(float)
use_name_fat = fat_in_name.notna() & ~(prod['nutrition_source'] == 'product_page')
prod.loc[use_name_fat, 'fat_100g'] = fat_in_name[use_name_fat]

hp_mozz = (typ == 'high_protein') & n.str.contains('mozzarella')

# which group is it? (name rules) - first match wins
GROUPS = [
    # topping, max 1 pack
    ('belag', 'gefluegel_aufschnitt', 'meat', typ.isin(['poulet_aufschnitt', 'trutenbrust']) & (g <= 120)
        & ~n.str.contains('spiess')),
    ('belag', 'schinken',  'meat', (typ == 'schinken') & (g <= 120)),
    ('belag', 'rauchlachs', 'fish', (typ == 'lachs') & (g <= 120) & n.str.contains('rauch|räucher|geräuchert|graved|flamm')),
    ('belag', 'thunfisch', 'fish', (typ == 'thunfisch') & (g <= 160) & prod['tuna_liquid'].isin(['wasser_saft', 'eigener_saft'])),
    ('belag', 'hartkaese', 'veg', typ.isin(['emmentaler', 'gruyere', 'emmentaler_scheiben', 'gruyere_scheiben']) & (g <= 100)),
    ('belag', 'mozzarella_light_hp', 'veg', (typ == 'light_mozzarella') | hp_mozz),
    ('belag', 'raeuchertofu', 'vegan', (typ == 'tofu') & n.str.contains('räucher|geräuchert') & g.notna()),
    # protein side, one cup / bottle
    ('side', 'proteinshake', 'veg', (typ == 'proteinshake') & (g <= 600)),
    ('side', 'magerquark', 'veg', (typ == 'magerquark') & (g <= 250)),
    ('side', 'huettenkaese', 'veg', (typ == 'huettenkaese') & (g <= 250)),
    ('side', 'skyr', 'veg', (typ == 'skyr') & (g <= 250)),
    ('side', 'protein_dessert', 'veg', (typ == 'high_protein') & (g <= 250)
        & n.str.contains('pudding|quark|joghurt|mousse|crème|creme|crunchy')),
]
prod['role'], prod['protein_group'], prod['diet'] = None, None, None
for role, grp, diet, mask in GROUPS:
    free = mask & prod['role'].isna()
    prod.loc[free, ['role', 'protein_group', 'diet']] = [role, grp, diet]
prot = prod[prod['role'].notna()].copy()

# portion: whole pack, but a 360 g tofu block (2x180) -> we eat half
prot['portion_g'] = prot['package_g']
big_tofu = (prot['protein_group'] == 'raeuchertofu') & (prot['package_g'] > 250)
prot.loc[big_tofu, 'portion_g'] = prot.loc[big_tofu, 'package_g'] / 2
prot['portion_rule'] = np.where(big_tofu, 'half_block', 'whole_pack')
# tuna: the label values are for the drained fish, a 150 g can has only ~75 % fish (assumption)
# -> we pay the whole can but only eat 75 % of the weight (if the shop already says Abtropfgewicht: 100 %)
prot['edible_share'] = 1.0
tuna_net = (prot['protein_group'] == 'thunfisch') & ~prot['size_text'].str.lower().str.contains('abtropf', na=False)
prot.loc[tuna_net, 'edible_share'] = 0.75
prot.loc[tuna_net, 'portion_rule'] = 'whole_can_75pct_fish'

# cooked picknick eggs: migros (only in the raw scrape) + coop "Pic-Nic" (in products_clean) -> 3 eggs
# nutrition for migros = coop Pic-Nic eggs page (same kind of product)
egg_ref = pages[pages['product'] == 'Prix Garantie Pic-Nic Eier aus Bodenhaltung 48g+ 10 Stück'].iloc[0]
eggs = raw[low.str.contains('picknick eier')].copy()
eggs['n_eggs'] = eggs['size_text'].str.extract(r'(\d+)')[0].astype(float)
eggs = eggs[eggs['price_chf'].notna() & eggs['n_eggs'].notna()]
egg_rows = pd.DataFrame({
    'store': eggs['store'], 'product': eggs['name'], 'price_chf': eggs['price_chf'], 'size_text': eggs['size_text'],
    'package_g': eggs['n_eggs'] * 50, 'kcal_100g': egg_ref['kcal_100g'], 'protein_100g': egg_ref['protein_100g'],
    'fat_100g': egg_ref['fat_100g'], 'carbs_100g': egg_ref['carbs_100g'],
    'nutrition_source': 'proxy: Prix Garantie Pic-Nic Eier (coop page)', 'url': eggs['url'], 'promo': eggs['promo']})
picnic = prod[(typ == 'eier') & n.str.contains('pic-?nic')].copy()          # coop, lidl, aldi
picnic['package_g'] = picnic['size_text'].str.extract(r'(\d+)\s*(?:stück|st)', flags=re.I)[0].astype(float) * 50
no_val = picnic['nutrition_source'] != 'product_page'
for col in ['kcal_100g', 'protein_100g', 'fat_100g', 'carbs_100g']:
    picnic.loc[no_val, col] = egg_ref[col]
picnic.loc[no_val, 'nutrition_source'] = 'proxy: Prix Garantie Pic-Nic Eier (coop page)'
egg_rows = pd.concat([egg_rows, picnic[egg_rows.columns]], ignore_index=True)
egg_rows['portion_g'] = egg_rows['package_g'].clip(upper=150)               # 3 eggs, or all if the pack has 2
egg_rows['portion_rule'] = 'max_3_eggs_of_pack'
egg_rows['role'], egg_rows['protein_group'], egg_rows['diet'], egg_rows['edible_share'] = 'belag', 'eier_gekocht', 'veg', 1.0
prot = pd.concat([prot, egg_rows], ignore_index=True)

# no protein value -> we can't use it (lidl own brand drinks: nothing on lidl.ch/.at)
prot = prot[prot['protein_100g'].notna() & prot['price_chf'].notna() & prot['portion_g'].notna()].copy()
# a few page values are missing -> the same product in another size / same brand (marked)
GAP_REF = {'Emmentaler Mild': 'Emmentaler Mild', 'You Skyr Mokka': 'You Skyr Vanille',
           'Klosterschinken ca. 120g': 'Del Maître Hinterschinken'}            # cooked ham, page has no carbs
for col in ['kcal_100g', 'fat_100g', 'carbs_100g']:
    for name, ref_name in GAP_REF.items():
        gap = (prot['name'] == name) & prot[col].isna() if 'name' in prot else (prot['product'] == name) & prot[col].isna()
        ref = pages[(pages['product'] == ref_name) & pages[col].notna()]
        if gap.any() and len(ref):
            prot.loc[gap, col] = ref[col].iloc[0]
            prot.loc[gap, 'nutrition_source'] += f' ({col} from {ref_name})'
prot['portion_price_chf'] = prot['price_chf'] / prot['package_g'] * prot['portion_g']
for col in ['kcal', 'protein', 'fat', 'carbs']:
    prot[f'{col}_portion'] = prot[f'{col}_100g'] * prot['portion_g'] * prot['edible_share'] / 100
# a "side" with less than 8 g protein is no protein side (lidl pudding 44 g)
prot = prot[~((prot['role'] == 'side') & (prot['protein_portion'] < 8))].copy()
# migros/coop "100 g" can be a counter price (Theke) -> you order 100 g there, still ok for lunch
prot['counter_price'] = ((prot['package_g'] == 100) & prot['store'].isin(['migros', 'coop'])
                         & prot['protein_group'].isin(['gefluegel_aufschnitt', 'schinken', 'rauchlachs', 'hartkaese']))
prot['layer'] = 'protein'
prot = prot.rename(columns={'product': 'name'})
prot_cols = ['store', 'role', 'protein_group', 'diet', 'name', 'price_chf', 'size_text', 'package_g', 'portion_g',
             'portion_rule', 'portion_price_chf', 'kcal_portion', 'protein_portion', 'fat_portion', 'carbs_portion',
             'nutrition_source', 'promo', 'counter_price', 'layer', 'url']
prot = prot[prot_cols].drop_duplicates(['store', 'name', 'price_chf', 'size_text'])

# =============================================================== save + quick report
os.makedirs(OUT_DIR, exist_ok=True)
carb.to_csv(f'{OUT_DIR}/lunch_carbs.csv', index=False)
fv.to_csv(f'{OUT_DIR}/lunch_fruitveg.csv', index=False)
prot.to_csv(f'{OUT_DIR}/lunch_protein.csv', index=False)
print('carb layer rows per store:', carb.groupby('store').size().to_dict())
print(carb.groupby(['store', 'portion_rule']).size().unstack(fill_value=0))
print('protein layer (role / group x store):')
print(prot.groupby(['role', 'protein_group', 'store']).size().unstack(fill_value=0))
print('fruit/veg rows per store and type:')
print(fv.groupby(['store', 'fv_type']).size().unstack(fill_value=0))
