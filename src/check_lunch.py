# check_lunch.py
# what this does (in short):
# 1) automatic checks on data/processed/lunch_ideas.csv -> prints OK or FAIL for every rule
# 2) prints the numbers for the report, made by code (prof review 02.12.: no hand written facts)
# run from the repo root, after build_lunch.py and combine_lunch.py:
#   python3 src/check_lunch.py
import pandas as pd

ideas = pd.read_csv('data/processed/lunch_ideas.csv')
carbs = pd.read_csv('data/processed/lunch_carbs.csv')
prot = pd.read_csv('data/processed/lunch_protein.csv')
fv = pd.read_csv('data/processed/lunch_fruitveg.csv')
a = ideas[ideas['set'] == 'all']
fails = 0


def check(name, ok):
    global fails
    print(('OK   ' if ok else 'FAIL ') + name)
    if not ok:
        fails += 1


# ---------- 1) checks ----------
parts = ideas[['carb_chf', 'belag_chf', 'side_chf', 'fruit_chf']].sum(axis=1)
check('sum of the 4 parts = till price', ((parts - ideas['price_chf']).abs() < 0.005).all())
check('protein >= 25 g', (ideas['protein_g'] >= 25).all())
check('400 <= kcal <= 1000', ideas['kcal'].between(400, 1000).all())
atwater = 4 * ideas['protein_g'] + 9 * ideas['fat_g'] + 4 * ideas['carbs_g']
check('kcal fit to protein/fat/carbs (Atwater, < 5 % off)', ((ideas['kcal'] - atwater).abs() / ideas['kcal'] < 0.05).all())
check('fat share re-calculated = saved', ((ideas['fat_g'] * 9 / ideas['kcal'] - ideas['fat_share']).abs() < 0.005).all())
check('low fat set: all <= 20 % kcal from fat', (ideas[ideas['set'] == 'low_fat']['fat_share'] <= 0.20).all())
# same NAME twice is allowed if it is another pack size (Felix 02.12., e.g. Coop PG Tortillas 320 g + 370 g)
# -> we only show a warning, so we can decide for the website
for col in ['carb', 'belag']:
    same_name = a[a.duplicated(['store', col], keep=False)]
    if len(same_name) > 0:
        print(f'WARN same {col} name twice (other pack size, allowed):', sorted(set(same_name[col])))
side_real = ideas[ideas['side_group'] != 'none']
check('no product twice per shop (side)', not side_real.duplicated(['set', 'store', 'side']).any())
check('same bread kind + topping kind only once per shop', not ideas.duplicated(['set', 'store', 'carb_group', 'belag_group']).any())
check('no empty values', ideas.drop(columns=['note']).notna().all().all())
check('between 50 and 60 ideas (set all)', 50 <= len(a) <= 60)

# ---------- 2) numbers for the report (set "all") ----------
print('\n== ideas per shop, till price and kcal')
print(a.groupby('store').agg(ideas=('price_chf', 'size'), cheapest=('price_chf', 'min'), most_expensive=('price_chf', 'max'),
                             kcal_min=('kcal', 'min'), kcal_max=('kcal', 'max'),
                             up_to_5chf=('price_chf', lambda p: (p <= 5).sum()), up_to_8chf=('price_chf', lambda p: (p <= 8).sum())))

print('\n== variety in the ideas (number of kinds, "keine Beilage" NOT counted)')
print(a.groupby('store').agg(bread=('carb_group', 'nunique'), topping=('belag_group', 'nunique'),
                             side=('side_group', lambda g: g[g != 'none'].nunique()), fruit_veg=('fv_type', 'nunique')))

print('\n== variety in the shop itself (products that pass our filters, not only the ideas)')
shop = pd.DataFrame({'bread_products': carbs.groupby('store').size(),
                     'topping_kinds': prot[prot['role'] == 'belag'].groupby('store')['protein_group'].nunique(),
                     'side_kinds': prot[prot['role'] == 'side'].groupby('store')['protein_group'].nunique(),
                     'fruit_veg_kinds': fv.groupby('store')['fv_type'].nunique()})
print(shop)
print('careful: Aldi fruit/veg = Lidl data (Aldi has no fruit/veg online)')

print('\n== cheapest idea per shop')
cheap = a.loc[a.groupby('store')['price_chf'].idxmin()]
print(cheap[['store', 'price_chf', 'carb', 'belag', 'side', 'fruitveg']].to_string(index=False))

print('\n== price of the parts per shop (min / median / max CHF)')
for col in ['carb_chf', 'belag_chf', 'fruit_chf']:
    print(col)
    print(a.groupby('store')[col].agg(['min', 'median', 'max']))

print('\n== CHF per 30 g protein (median) -> which shop is cheaper for protein')
print(a.groupby('store')['chf_per_30g_protein'].median().sort_values())

print('\n== estimates (share of ideas per shop)')
print(a.groupby('store')[['price_estimated', 'nutrition_estimated']].mean().round(2))
print('nutrition_estimated = bread, topping or side not from the exact product page')
print('fruit/veg nutrition: share ai_estimate =', round((fv['nutrition_source'].str.startswith('ai_estimate')).mean(), 2))

print('\n== other facts')
print('ideas with leftovers of the bread pack:', (a['lunches_from_bread_pack'] > 1).sum(), 'of', len(a))
print('dominated ideas (cheaper AND more protein exists in same shop + diet):', a['dominated'].sum(), 'of', len(a))
print('ideas with a sale price (promo):', a['promo_price'].sum())
print('ideas in the low fat set:', (ideas['set'] == 'low_fat').sum())

print('\nALL CHECKS OK' if fails == 0 else f'\n{fails} CHECK(S) FAILED')
