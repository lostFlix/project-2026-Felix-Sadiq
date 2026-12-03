# combine_lunch.py
# what this does (in short):
# Q4 "Build Your Lunch": we put the 4 layers together to lunch ideas per shop
#   lunch = bread (carb) + ONE topping (belag) + ONE protein side + ONE fruit/veg
# rules (Felix 02.12.):
#   - at least 25 g protein for the whole lunch, no upper limit (we sort on the website)
#   - 400 to 1000 kcal
#   - every bread, topping and side only ONCE per shop -> no 8x the same roll
#   - fruit/veg can repeat (an apple is an apple), but the kind rotates (apple, banana, carrot ...)
#   - max 3 lunches per kind of topping per shop (3x ham, 3x salmon ...) -> about 50-60 ideas in total
#   - every 2nd lunch WITHOUT protein side, if bread + topping + fruit already have 25 g protein
#   - we rotate the groups (toast, wrap, laugen ... / schinken, lachs, tofu ... / skyr, quark, shake ...)
#   - low fat switch: max 20 % of the kcal from fat -> we build a second set only with low fat lunches
#   - PRICE = what the student pays at the till (whole packs), not a portion price (Felix 02.12.)
#     -> a 750 g toast costs its full price, the rest of the pack is shown as a note
# Output: data/processed/lunch_ideas.csv
import math
import re
import pandas as pd

carbs = pd.read_csv('data/processed/lunch_carbs.csv')
prot = pd.read_csv('data/processed/lunch_protein.csv')
fv = pd.read_csv('data/processed/lunch_fruitveg.csv')

# thresholds = OUR rules (Felix 02.12.), not from an official guideline -> named as assumption in the report
MIN_PROTEIN = 25          # g protein per lunch, our 'high protein' line
MIN_KCAL, MAX_KCAL = 400, 1000   # a lunch should fill you, but not be 2 meals
LOW_FAT_SHARE = 0.20      # max 20 % of kcal from fat (1 g fat = 9 kcal)
MAX_PER_BELAG_GROUP = 3
MAX_PER_CARB_GROUP = 5     # e.g. max 5x zopf per shop (Felix)
# vegan set (Felix 02.12.): we assume a bread is vegan unless the name says butter, cheese, milk ... (names only, no label check)
NOT_VEGAN_BREAD = r'butter|zopf|käse|milch|brioche|weggli'

# B2 fix (prof review 02.12.): which values are only estimates?
# nutrition: real value = taken from the page of the exact product (product_page / product / openfoodfacts)
#            everything else (ai_estimate, reference, proxy, BLV average, lidl.at, rewe.de) = estimate
# price: Aldi has no fruit/veg online -> those prices are copied from Lidl (price_source 'estimate ...')
REAL_NUTRITION = ('product_page', 'product', 'openfoodfacts')

NO_SIDE = {'name': 'keine Beilage', 'protein_group': 'none', 'price': 0.0, 'nutrition_source': 'none',
           'price_chf': 0.0, 'package_g': 0.0, 'portion_g': 0.0,
           'kcal_portion': 0.0, 'protein_portion': 0.0, 'fat_portion': 0.0, 'carbs_portion': 0.0}


# 1) give every bread a group, so we can rotate them
CARB_GROUPS = [('wrap', r'wrap|tortilla'), ('laugen', r'laugen|brezel'), ('toast', r'toast'),
               ('baguette_ciabatta', r'baguette|ciabatta|focaccia'), ('zopf_weggli', r'zopf|weggli'),
               ('fladenbrot', r'fladen'), ('schnittbrot', r'brot|schnitt')]


def carb_group(name):
    n = name.lower()
    for group, rx in CARB_GROUPS:
        if re.search(rx, n):
            return group
    return 'broetchen'      # everything else is a roll (brötli, bürli, semmel ...)


carbs['carb_group'] = carbs['name'].apply(carb_group)

# what you pay at the till for each part of the lunch
# bread: whole pack(s), 2 pretzels = 2x the price
carbs['n_packs'] = ((carbs['portion_g'] / carbs['pack_g']) - 0.01).apply(math.ceil)
carbs['checkout'] = carbs['n_packs'] * carbs['price_chf']
# topping + side: the whole pack (half a tofu block still means you buy the block)
prot['checkout'] = prot['price_chf']
# fruit/veg: only loose or single pieces (see build_lunch.py) -> you pay one whole piece
fv['checkout'] = fv['piece_price_chf'].round(2)          # the scale at the till rounds to the cent
UNIT = {'per_piece': '1 Stück', 'per_kg': '1 Stück lose (kg-Preis)', 'whole_box': '1 Schale'}
fv['buy_unit'] = fv['price_basis'].map(UNIT)


# 2) round robin: cheapest first inside a group, then we take one of each group in turn
# -> e.g. cheapest toast, cheapest wrap, cheapest laugen, then the 2nd cheapest toast ...
def round_robin(df, group_col, price_col):
    df = df.sort_values(price_col).copy()
    df['rank_in_group'] = df.groupby(group_col).cumcount()
    return df.sort_values(['rank_in_group', price_col])


def totals(parts):
    """sum up price and nutrition of the 4 parts of one lunch"""
    t = {}
    for col in ['kcal', 'protein', 'fat', 'carbs']:
        t[col] = sum(p[f'{col}_portion'] for p in parts)
    t['price'] = sum(p['price'] for p in parts)
    t['fat_share'] = t['fat'] * 9 / t['kcal']
    return t


def hunger(kcal):
    """label for the website: small / normal / big hunger"""
    if kcal < 550:
        return 'kleiner Hunger'
    if kcal <= 800:
        return 'normaler Hunger'
    return 'grosser Hunger'


def leftover_notes(carb, belag, side):
    """if we only eat a part of a pack, the website tells you what you really buy"""
    notes = []
    if carb['pack_g'] > carb['portion_g'] * 1.2:
        n = carb['pack_g'] / carb['portion_g']
        notes.append(f"{carb['name']}: du kaufst {carb['pack_g']:.0f} g, isst ca. {carb['portion_g']:.0f} g -> reicht für ca. {n:.0f} Lunches")
    for part in [belag, side]:
        if part['portion_g'] and part['package_g'] > part['portion_g'] * 1.2:
            notes.append(f"{part['name']}: du isst ca. {part['portion_g']:.0f} von {part['package_g']:.0f} g, Rest für den nächsten Tag")
    return ' | '.join(notes)


# 3) build the lunches for one shop (greedy: first lunch that fits the rules wins)
def build_store(store, low_fat, vegan=False):
    b = round_robin(prot[(prot['store'] == store) & (prot['role'] == 'belag')], 'protein_group', 'checkout')
    s = round_robin(prot[(prot['store'] == store) & (prot['role'] == 'side')], 'protein_group', 'checkout')
    c = round_robin(carbs[carbs['store'] == store], 'carb_group', 'checkout')
    f = round_robin(fv[fv['store'] == store], 'fv_type', 'checkout')
    if vegan:                                          # only vegan toppings, no (dairy) side, no butter/milk bread
        b = b[b['diet'] == 'vegan']
        s = s.iloc[0:0]
        c = c[~c['name'].str.contains(NOT_VEGAN_BREAD, case=False)]
    for df in [b, s, c, f]:
        df['price'] = df['checkout']                   # from here on: price = till price
    # fruit: cheapest product of each kind, the kinds take turns (repeats are ok)
    fruit_kinds = f.sort_values('price').groupby('fv_type').head(1).sort_values('price')
    used_carbs, used_sides = set(), set()
    per_group = {}                                     # how many lunches per kind of topping
    per_carb_group = {}                                # how many lunches per kind of bread
    used_combos = set()                                # B4 fix: same bread kind + same topping kind only once per shop
    lunches = []
    for bi, belag in b.iterrows():                     # every topping gets one try
        if per_group.get(belag['protein_group'], 0) >= MAX_PER_BELAG_GROUP:
            continue
        found = False
        fruit = fruit_kinds.iloc[len(lunches) % len(fruit_kinds)]
        # every 2nd lunch: try first without protein side
        side_options = [(None, NO_SIDE)] if (len(lunches) % 2 == 1 or vegan) else []
        side_options += [(si, side) for si, side in s.iterrows()]
        for ci, carb in c.iterrows():
            if ci in used_carbs or per_carb_group.get(carb['carb_group'], 0) >= MAX_PER_CARB_GROUP:
                continue
            if (carb['carb_group'], belag['protein_group']) in used_combos:
                continue
            for si, side in side_options:
                if si in used_sides:
                    continue
                t = totals([belag, side, carb, fruit])
                if t['protein'] < MIN_PROTEIN or not (MIN_KCAL <= t['kcal'] <= MAX_KCAL):
                    continue
                if low_fat and t['fat_share'] > LOW_FAT_SHARE:
                    continue
                # price_max_chf = the same lunch with the MOST EXPENSIVE product of the same kind (not a range of this exact lunch)
                side_max = s[s['protein_group'] == side['protein_group']]['price'].max() if si is not None else 0.0
                price_max = (b[b['protein_group'] == belag['protein_group']]['price'].max() + side_max
                             + c[c['carb_group'] == carb['carb_group']]['price'].max()
                             + f[f['fv_type'] == fruit['fv_type']]['price'].max())
                # fruit/veg nutrition is always an estimate (no product pages) -> not counted here, see check_lunch.py
                nutrition_est = any(not str(p['nutrition_source']).startswith(REAL_NUTRITION)
                                    for p in [belag, carb] + ([side] if si is not None else []))
                price_est = str(fruit['price_source']).startswith('estimate')
                lunches.append({
                    'store': store, 'set': 'vegan' if vegan else ('low_fat' if low_fat else 'all'),
                    'carb': carb['name'], 'carb_group': carb['carb_group'],
                    'belag': belag['name'], 'belag_group': belag['protein_group'],
                    'side': side['name'], 'side_group': side['protein_group'],
                    'fruitveg': fruit['name'], 'fv_type': fruit['fv_type'],
                    'diet': 'vegan' if vegan else (belag['diet'] if belag['diet'] in ['meat', 'fish'] else 'vegetarian'),
                    'protein_g': round(t['protein'], 1), 'kcal': round(t['kcal']), 'fat_g': round(t['fat'], 1),
                    'carbs_g': round(t['carbs'], 1), 'fat_share': round(t['fat_share'], 3),
                    'low_fat': t['fat_share'] <= LOW_FAT_SHARE,
                    'hunger': hunger(t['kcal']),
                    'price_chf': round(t['price'], 2), 'price_max_chf': round(price_max, 2),
                    'carb_chf': round(carb['price'], 2), 'belag_chf': round(belag['price'], 2),
                    'side_chf': round(side['price'], 2), 'fruit_chf': round(fruit['price'], 2),
                    'fruit_buy_unit': fruit['buy_unit'],
                    'chf_per_30g_protein': round(t['price'] / t['protein'] * 30, 2),
                    'note': leftover_notes(carb, belag, side),
                    'lunches_from_bread_pack': int(carb['pack_g'] // carb['portion_g']),   # M4: how many lunches the bread pack lasts
                    'promo_price': bool(belag.get('promo', 0) == 1 or (si is not None and side.get('promo', 0) == 1)),   # M10: sale price used
                    'price_estimated': price_est, 'nutrition_estimated': nutrition_est,
                    'has_estimates': price_est or nutrition_est})
                used_carbs.add(ci)
                used_combos.add((carb['carb_group'], belag['protein_group']))
                if si is not None:
                    used_sides.add(si)
                per_group[belag['protein_group']] = per_group.get(belag['protein_group'], 0) + 1
                per_carb_group[carb['carb_group']] = per_carb_group.get(carb['carb_group'], 0) + 1
                found = True
                break
            if found:
                break
    return lunches


# 4) all shops, normal set + low fat set
rows = []
for store in ['aldi', 'lidl', 'coop', 'migros']:
    for low_fat in [False, True]:
        rows += build_store(store, low_fat)
    rows += build_store(store, False, vegan=True)     # vegan set: tofu etc., no dairy side, no butter/milk bread
ideas = pd.DataFrame(rows)


# 5) M3: 'dominated' = in the same shop, set and diet there is another lunch that is cheaper (or equal)
#    AND has more (or equal) protein -> not wrong (we want variety), but the website can show the best ones
def is_dominated(row):
    o = ideas[(ideas['store'] == row['store']) & (ideas['set'] == row['set']) & (ideas['diet'] == row['diet'])]
    o = o.drop(row.name)
    better = (o['price_chf'] <= row['price_chf']) & (o['protein_g'] >= row['protein_g'])
    strictly = (o['price_chf'] < row['price_chf']) | (o['protein_g'] > row['protein_g'])
    return bool((better & strictly).any())


ideas['dominated'] = ideas.apply(is_dominated, axis=1)
ideas.to_csv('data/processed/lunch_ideas.csv', index=False)
print(ideas.groupby(['store', 'set']).size().unstack(fill_value=0))
