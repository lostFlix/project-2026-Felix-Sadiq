# app.py - Protein Lunch Finder (Q4 "Build Your Lunch")
# start from the repo root:  streamlit run app/app.py
# data: data/processed/lunch_ideas.csv (made by src/build_lunch.py + src/combine_lunch.py)
# price = what you pay at the till (whole packs), see src/combine_lunch.py
import pandas as pd
import streamlit as st

st.set_page_config(page_title="Protein Lunch Finder", page_icon="🥪", layout="wide")

STORES = {'aldi': 'Aldi', 'lidl': 'Lidl', 'coop': 'Coop', 'migros': 'Migros'}
DIETS = {'meat': 'Fleisch', 'fish': 'Fisch', 'vegetarian': 'Vegetarisch', 'vegan': 'Vegan'}
HUNGER = ['kleiner Hunger', 'normaler Hunger', 'grosser Hunger']


# ---------------------------------------------------------------- functions
@st.cache_data
def load_ideas():
    """read the lunch ideas once (cache = streamlit does not read the file again on every click)"""
    df = pd.read_csv('data/processed/lunch_ideas.csv')
    df['shop'] = df['store'].map(STORES)
    df['diet_de'] = df['diet'].map(DIETS)
    df['protein_per_100kcal'] = (df['protein_g'] / df['kcal'] * 100).round(1)
    # short text of what you buy, e.g. "Toast + Thon + Quark + Apfel"
    parts = df[['carb', 'belag', 'side', 'fruitveg']].where(df[['carb', 'belag', 'side', 'fruitveg']] != 'keine Beilage')
    df['einkauf'] = parts.apply(lambda row: ' + '.join(row.dropna()), axis=1)
    return df


def filter_ideas(df, shops, max_price, low_fat, vegan, hunger, diets, only_pareto):
    """all filters from the sidebar in one place -> returns the lunches that fit"""
    if vegan:
        out = df[df['set'] == 'vegan']                      # vegan = own set: tofu, no dairy side, no butter/milk bread
        out = out[out['low_fat']] if low_fat else out
    else:
        out = df[df['set'] == ('low_fat' if low_fat else 'all')]   # low fat = own set, built with the 20 % rule
        out = out[out['diet_de'].isin(diets)]
    out = out[out['shop'].isin(shops) & (out['price_chf'] <= max_price)]
    out = out[out['hunger'].isin(hunger)]
    if only_pareto:
        out = out[~out['dominated']]     # only lunches where nothing in the same shop is cheaper AND has more protein
    return out


def best_of(df, column, lowest=False):
    """the one lunch with the highest (or lowest) value in a column"""
    if df.empty:
        return None
    return df.loc[df[column].idxmin()] if lowest else df.loc[df[column].idxmax()]


def cheap_and_protein(df):
    """prof question 3: cheapest AND most protein -> lowest price per 30 g protein"""
    return best_of(df, 'chf_per_30g_protein', lowest=True)


def week_plan(df, days=5):
    """5 lunches for a week: best price per 30 g protein first,
    but every day another kind of topping AND another bread -> no 5x tuna toast"""
    plan, used_belag, used_carb = [], set(), set()
    for _, row in df.sort_values('chf_per_30g_protein').iterrows():
        if row['belag_group'] in used_belag or row['carb_group'] in used_carb:
            continue
        plan.append(row)
        used_belag.add(row['belag_group'])
        used_carb.add(row['carb_group'])
        if len(plan) == days:
            break
    return pd.DataFrame(plan)


def lunch_card(title, row, value_text):
    """one box with a lunch: title, the main number, and what you buy"""
    with st.container(border=True):
        st.caption(title)
        if row is None:
            st.write('Keine Idee passt zu deinen Filtern.')
            return
        st.metric(f"{row['shop']} · CHF {row['price_chf']:.2f}", value_text)
        st.write(row['einkauf'])
        st.caption(f"{row['kcal']} kcal · {row['protein_g']:.0f} g Protein · {row['diet_de']}")


def price_breakdown(row):
    """what each part costs at the till + what is left over"""
    parts = pd.DataFrame({
        'Teil': ['Brot', 'Belag', 'Beilage', 'Obst/Gemüse'],
        'Produkt': [row['carb'], row['belag'], row['side'], f"{row['fruitveg']} ({row['fruit_buy_unit']})"],
        'CHF': [row['carb_chf'], row['belag_chf'], row['side_chf'], row['fruit_chf']]})
    st.dataframe(parts[parts['Produkt'] != 'keine Beilage'], hide_index=True)
    if isinstance(row['note'], str) and row['note']:
        st.info('Rest für später: ' + row['note'].replace(' | ', ' · '))
    if row['promo_price']:
        st.warning('Enthält einen Aktionspreis – normal etwas teurer.')
    if row['price_estimated'] or row['nutrition_estimated']:
        st.caption('Teilweise geschätzte Werte (Aldi-Obstpreise = Lidl-Preise, Brot-Nährwerte oft Referenzwerte).')


# ---------------------------------------------------------------- sidebar filters
ideas = load_ideas()
st.sidebar.header('Filter')
shops = st.sidebar.multiselect('Laden', list(STORES.values()), default=list(STORES.values()))
max_price = st.sidebar.slider('Max. Preis an der Kasse (CHF)', 2.5, 13.0, 13.0, 0.5)
hunger = st.sidebar.multiselect('Hunger', HUNGER, default=HUNGER)
diets = st.sidebar.multiselect('Ernährung', ['Fleisch', 'Fisch', 'Vegetarisch'], default=['Fleisch', 'Fisch', 'Vegetarisch'])
vegan = st.sidebar.toggle('Vegan (eigenes Set)')
low_fat = st.sidebar.toggle('Low-Fat (max. 20 % der kcal aus Fett)')
only_pareto = st.sidebar.toggle('Nur Bestenliste (Pareto)',
                                help='Zeigt nur Lunches, zu denen es im selben Laden nichts gibt, '
                                     'das billiger ist UND mehr Protein hat.')
df = filter_ideas(ideas, shops, max_price, low_fat, vegan, hunger, diets, only_pareto)

# ---------------------------------------------------------------- page
st.title('🥪 Protein Lunch Finder')
st.write('Du hast Hunger, willst einen gesunden Lunch ohne Kochen und an der Kasse wenig zahlen. '
         f'**{len(df)} von {len(ideas[ideas["set"] == "all"])} Ideen** passen zu deinen Filtern.')

# the 4 questions from the prof, answered live with the current filters
c1, c2, c3, c4 = st.columns(4)
with c1:
    r = best_of(df, 'price_chf', lowest=True)
    lunch_card('💸 Billigster Lunch', r, f"CHF {r['price_chf']:.2f}" if r is not None else '')
with c2:
    r = best_of(df, 'protein_g')
    lunch_card('💪 Meistes Protein', r, f"{r['protein_g']:.0f} g" if r is not None else '')
with c3:
    r = cheap_and_protein(df)
    lunch_card('🎯 Bestes Preis-Protein-Verhältnis', r, f"CHF {r['chf_per_30g_protein']:.2f} / 30 g Protein" if r is not None else '')
with c4:
    r = best_of(df, 'protein_per_100kcal')
    lunch_card('⚖️ Meistes Protein pro kcal', r, f"{r['protein_per_100kcal']} g / 100 kcal" if r is not None else '')

tab1, tab2, tab3 = st.tabs(['🔎 Lunch finden', '🏆 Ranking', '📅 Wochenplan'])

with tab1:
    if df.empty:
        st.write('Keine Idee passt. Lockere die Filter.')
    else:
        pick = st.selectbox('Lunch wählen', df.sort_values('price_chf')['einkauf'] + ' – CHF '
                            + df.sort_values('price_chf')['price_chf'].map('{:.2f}'.format))
        row = df.loc[(df['einkauf'] + ' – CHF ' + df['price_chf'].map('{:.2f}'.format)) == pick].iloc[0]
        a, b, c, d = st.columns(4)
        a.metric('Kasse', f"CHF {row['price_chf']:.2f}")
        b.metric('Protein', f"{row['protein_g']:.0f} g")
        c.metric('Kalorien', f"{row['kcal']} kcal")
        d.metric('Fett-Anteil', f"{row['fat_share'] * 100:.0f} %")
        st.caption(f"{row['shop']} · {row['hunger']} · {row['diet_de']}")
        price_breakdown(row)

with tab2:
    sort_options = {'Preis (billig zuerst)': ('price_chf', True), 'Protein': ('protein_g', False),
                    'CHF pro 30 g Protein': ('chf_per_30g_protein', True),
                    'Protein pro 100 kcal': ('protein_per_100kcal', False)}
    choice = st.radio('Sortieren nach', list(sort_options), horizontal=True)
    col, ascending = sort_options[choice]
    table = df.sort_values(col, ascending=ascending)[
        ['shop', 'einkauf', 'price_chf', 'protein_g', 'kcal', 'chf_per_30g_protein', 'protein_per_100kcal', 'diet_de']]
    st.dataframe(table.rename(columns={'shop': 'Laden', 'einkauf': 'Einkauf', 'price_chf': 'CHF',
                                       'protein_g': 'Protein g', 'chf_per_30g_protein': 'CHF / 30 g Protein',
                                       'protein_per_100kcal': 'g Protein / 100 kcal', 'diet_de': 'Ernährung'}),
                 hide_index=True)
    st.subheader('Läden im Vergleich')
    shop_table = df.groupby('shop').agg(Ideen=('price_chf', 'size'), Billigste=('price_chf', 'min'),
                                        Median_CHF_pro_30g_Protein=('chf_per_30g_protein', 'median'))
    st.dataframe(shop_table.sort_values('Median_CHF_pro_30g_Protein'))
    st.bar_chart(shop_table['Median_CHF_pro_30g_Protein'])

with tab3:
    st.write('5 Lunches für die Woche: bestes Preis-Protein-Verhältnis, aber jeden Tag anderes Brot und anderer Belag.')
    plan = week_plan(df)
    if plan.empty:
        st.write('Keine Idee passt. Lockere die Filter.')
    else:
        plan.insert(0, 'Tag', ['Mo', 'Di', 'Mi', 'Do', 'Fr'][:len(plan)])
        st.dataframe(plan[['Tag', 'shop', 'einkauf', 'price_chf', 'protein_g', 'kcal']]
                     .rename(columns={'shop': 'Laden', 'einkauf': 'Einkauf', 'price_chf': 'CHF', 'protein_g': 'Protein g'}),
                     hide_index=True)
        a, b = st.columns(2)
        a.metric('Woche an der Kasse', f"CHF {plan['price_chf'].sum():.2f}")
        b.metric('Protein pro Tag (Schnitt)', f"{plan['protein_g'].mean():.0f} g")
        if len(plan) < 5:
            st.caption('Mit diesen Filtern gibt es nicht genug verschiedene Brote/Beläge für 5 Tage.')

st.caption('Daten: Websites von Aldi, Lidl, Coop, Migros (Nov./Dez. 2026). Preise = Kassenpreis ganzer Packungen. '
           'Regeln: ≥ 25 g Protein, 400–1000 kcal (von uns gesetzt).')
