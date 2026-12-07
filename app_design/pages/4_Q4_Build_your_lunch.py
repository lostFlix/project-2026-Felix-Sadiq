# Q4 - Build your lunch (the main question of our Protein Lunch Finder)
# same page as app/pages/4_Q4_Build_your_lunch.py, only the look is different
# data: data/processed/lunch_ideas.csv (made by src/build_lunch.py + src/combine_lunch.py)
# price = what you pay at the till (whole packs), see src/combine_lunch.py
import altair as alt
import pandas as pd
import streamlit as st
import style

STORES = {'aldi': 'Aldi', 'lidl': 'Lidl', 'coop': 'Coop', 'migros': 'Migros'}
DIETS = {'meat': 'Meat', 'fish': 'Fish', 'vegetarian': 'Vegetarian', 'vegan': 'Vegan'}
HUNGER = {'kleiner Hunger': 'small hunger', 'normaler Hunger': 'normal hunger', 'grosser Hunger': 'big hunger'}
BUY_UNIT = {'1 Stück lose (kg-Preis)': '1 piece, loose (price per kg)', '1 Stück': '1 piece', '1 Schale': '1 tray'}


# 1) functions
@st.cache_data
def load_ideas():
    """read the lunch ideas once (cache = streamlit does not read the file again on every click)"""
    df = pd.read_csv('data/processed/lunch_ideas.csv')
    df['shop'] = df['store'].map(STORES)
    df['diet_en'] = df['diet'].map(DIETS)
    df['hunger_en'] = df['hunger'].map(HUNGER)
    df['protein_per_100kcal'] = (df['protein_g'] / df['kcal'] * 100).round(1)
    # short text of what you buy, e.g. "Toast + Tuna + Quark + Apple" (product names stay like in the shop)
    parts = df[['carb', 'belag', 'side', 'fruitveg']].where(df[['carb', 'belag', 'side', 'fruitveg']] != 'keine Beilage')
    df['shopping'] = parts.apply(lambda row: ' + '.join(row.dropna()), axis=1)
    # the note in the csv is german -> english
    df['note_en'] = (df['note'].str.replace(': du kaufst ', ': you buy ', regex=False)
                               .str.replace(', isst ca. ', ', you eat about ', regex=False)
                               .str.replace(' -> reicht für ca. ', ' -> enough for about ', regex=False)
                               .str.replace(' Lunches', ' lunches', regex=False)
                               .str.replace(': du isst ca. ', ': you eat about ', regex=False)
                               .str.replace(', Rest für den nächsten Tag', ', rest for the next day', regex=False)
                               .str.replace(' von ', ' of ', regex=False))
    return df


def filter_ideas(df, shops, max_price, low_fat, vegan, hunger, diets, only_pareto):
    """all filters from the sidebar in one place -> returns the lunches that fit"""
    if vegan:
        out = df[df['set'] == 'vegan']                      # vegan = own set: tofu, no dairy side, no butter/milk bread
        out = out[out['low_fat']] if low_fat else out
    else:
        out = df[df['set'] == ('low_fat' if low_fat else 'all')]   # low fat = own set, built with the 20 % rule
        out = out[out['diet_en'].isin(diets)]
    out = out[out['shop'].isin(shops) & (out['price_chf'] <= max_price)]
    out = out[out['hunger_en'].isin(hunger)]
    if only_pareto:
        out = out[~out['dominated']]     # only lunches where nothing in the same shop is cheaper AND has more protein
    return out


def best_of(df, column, lowest=False):
    """the one lunch with the highest (or lowest) value in a column"""
    if df.empty:
        return None
    return df.loc[df[column].idxmin()] if lowest else df.loc[df[column].idxmax()]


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
    with style.card("q4_" + title.replace(" ", "_")):
        st.caption(title)
        if row is None:
            st.write('No lunch fits your filters.')
            return
        st.metric(f"{row['shop']} · CHF {row['price_chf']:.2f}", value_text)
        st.write(row['shopping'])
        st.caption(f"{row['kcal']} kcal · {row['protein_g']:.0f} g protein · {row['diet_en']}")


def price_breakdown(row):
    """what each part costs at the till + what is left over"""
    parts = pd.DataFrame({
        'Part': ['Bread', 'Topping', 'Side', 'Fruit/veg'],
        'Product': [row['carb'], row['belag'], row['side'], f"{row['fruitveg']} ({BUY_UNIT.get(row['fruit_buy_unit'], row['fruit_buy_unit'])})"],
        'CHF': [row['carb_chf'], row['belag_chf'], row['side_chf'], row['fruit_chf']]})
    st.dataframe(parts[parts['Product'] != 'keine Beilage'], hide_index=True)
    if isinstance(row['note_en'], str) and row['note_en']:
        st.info('Left for later: ' + row['note_en'].replace(' | ', ' · '))
    if row['promo_price']:
        st.warning('Contains a promo price, normally a bit more expensive.')


# 2) sidebar filters
ideas = load_ideas()
st.sidebar.header('Filters')
shops = st.sidebar.multiselect('Shop', list(STORES.values()), default=list(STORES.values()))
max_price = st.sidebar.slider('Max. price at the till (CHF)', 2.5, 13.0, 13.0, 0.5)
hunger = st.sidebar.multiselect('Hunger', list(HUNGER.values()), default=list(HUNGER.values()))
diets = st.sidebar.multiselect('Diet', ['Meat', 'Fish', 'Vegetarian'], default=['Meat', 'Fish', 'Vegetarian'])
vegan = st.sidebar.toggle('Vegan (own set)')
low_fat = st.sidebar.toggle('Low fat (max. 20 % of kcal from fat)')
only_pareto = st.sidebar.toggle('Best list only (Pareto)',
                                help='Only shows lunches where nothing in the same shop is cheaper AND has more protein.')
df = filter_ideas(ideas, shops, max_price, low_fat, vegan, hunger, diets, only_pareto)

# 3) page
style.hero(4, 'Build your lunch.', 'You are hungry, want a healthy lunch without cooking and want to pay little at the till. '
           'One lunch = bread + one topping + one protein side + one fruit/veg, at least 25 g protein.', style.PURPLE)
st.write(f'**{len(df)} of {len(ideas[ideas["set"] == "all"])} ideas** fit your filters.')

# the 4 questions from the prof, answered live with the current filters
c1, c2, c3, c4 = st.columns(4)
with c1:
    r = best_of(df, 'price_chf', lowest=True)
    lunch_card('Cheapest lunch', r, f"CHF {r['price_chf']:.2f}" if r is not None else '')
with c2:
    r = best_of(df, 'protein_g')
    lunch_card('Most protein', r, f"{r['protein_g']:.0f} g" if r is not None else '')
with c3:
    r = best_of(df, 'chf_per_30g_protein', lowest=True)   # cheapest AND most protein -> lowest price per 30 g protein
    lunch_card('Best price per protein', r, f"CHF {r['chf_per_30g_protein']:.2f} / 30 g protein" if r is not None else '')
with c4:
    r = best_of(df, 'protein_per_100kcal')
    lunch_card('Most protein per kcal', r, f"{r['protein_per_100kcal']} g / 100 kcal" if r is not None else '')

tab1, tab2, tab3 = st.tabs(['Find a lunch', 'Ranking', 'Week plan'])

with tab1:
    if df.empty:
        st.write('No lunch fits. Loosen the filters.')
    else:
        labels = df['shopping'] + ' – CHF ' + df['price_chf'].map('{:.2f}'.format)
        pick = st.selectbox('Pick a lunch', labels.loc[df.sort_values('price_chf').index])
        row = df.loc[labels == pick].iloc[0]
        a, b, c, d = st.columns(4)
        a.metric('Till', f"CHF {row['price_chf']:.2f}")
        b.metric('Protein', f"{row['protein_g']:.0f} g")
        c.metric('Calories', f"{row['kcal']} kcal")
        d.metric('Fat share', f"{row['fat_share'] * 100:.0f} %")
        st.caption(f"{row['shop']} · {row['hunger_en']} · {row['diet_en']}")
        price_breakdown(row)

with tab2:
    sort_options = {'Price (cheapest first)': ('price_chf', True), 'Protein': ('protein_g', False),
                    'CHF per 30 g protein': ('chf_per_30g_protein', True),
                    'Protein per 100 kcal': ('protein_per_100kcal', False)}
    choice = st.radio('Sort by', list(sort_options), horizontal=True)
    col, ascending = sort_options[choice]
    table = df.sort_values(col, ascending=ascending)[
        ['shop', 'shopping', 'price_chf', 'protein_g', 'kcal', 'chf_per_30g_protein', 'protein_per_100kcal', 'diet_en']]
    st.dataframe(table.rename(columns={'shop': 'Shop', 'shopping': 'Shopping', 'price_chf': 'CHF',
                                       'protein_g': 'Protein g', 'chf_per_30g_protein': 'CHF / 30 g protein',
                                       'protein_per_100kcal': 'g protein / 100 kcal', 'diet_en': 'Diet'}),
                 hide_index=True)
    st.subheader('Shops compared')
    shop_table = df.groupby('shop').agg(Ideas=('price_chf', 'size'), Cheapest=('price_chf', 'min'),
                                        Median_CHF_per_30g_protein=('chf_per_30g_protein', 'median'))
    st.dataframe(shop_table.sort_values('Median_CHF_per_30g_protein'))
    #every lunch idea as a dot: price at the till vs protein, hover shows what you buy
    st.subheader('Price vs. protein')
    st.caption('Every dot is a lunch idea. Shift + scroll to zoom, drag to move, click a shop in the legend to show only that shop.')
    shop_pick = alt.selection_point(fields=['shop'], bind='legend')
    dots = alt.Chart(df).mark_circle(size=140, stroke='white', strokeWidth=1).encode(
        x=alt.X('price_chf:Q', title='Price at the till (CHF)'),
        y=alt.Y('protein_g:Q', title='Protein (g)'),
        color=alt.Color('shop:N', scale=style.shop_scale(), legend=alt.Legend(title=None, orient='top')),
        opacity=alt.condition(shop_pick, alt.value(0.85), alt.value(0.06)),
        tooltip=[alt.Tooltip('shopping:N', title='You buy'), alt.Tooltip('shop:N', title='Shop'),
                 alt.Tooltip('price_chf:Q', title='CHF', format='.2f'), alt.Tooltip('protein_g:Q', title='Protein g', format='.0f'),
                 alt.Tooltip('kcal:Q', title='kcal'), alt.Tooltip('chf_per_30g_protein:Q', title='CHF / 30 g protein', format='.2f')]
    ).add_params(shop_pick).add_params(style.zoom())
    style.show(dots, height=420)
    sel = style.hover('shop')
    med = shop_table.reset_index()
    shop_bars = alt.Chart(med).mark_bar(cornerRadiusTopLeft=12, cornerRadiusTopRight=12, width=70).encode(
        x=alt.X('shop:N', sort='y', title=None, axis=alt.Axis(labelFontSize=14, labelColor=style.INK, labelFontWeight=600, labelAngle=0, ticks=False)),
        y=alt.Y('Median_CHF_per_30g_protein:Q', title='Median CHF per 30 g protein'),
        color=alt.Color('shop:N', scale=style.shop_scale(), legend=None),
        opacity=alt.condition(sel, alt.value(1), alt.value(0.35)),
        tooltip=[alt.Tooltip('shop:N', title='Shop'), alt.Tooltip('Ideas:Q', title='Ideas'),
                 alt.Tooltip('Cheapest:Q', title='Cheapest lunch CHF', format='.2f'),
                 alt.Tooltip('Median_CHF_per_30g_protein:Q', title='Median CHF / 30 g protein', format='.2f')]).add_params(sel)
    bar_text = alt.Chart(med).mark_text(dy=-12, fontSize=15, fontWeight=700, color=style.INK).encode(
        x=alt.X('shop:N', sort='y'), y='Median_CHF_per_30g_protein:Q', text=alt.Text('Median_CHF_per_30g_protein:Q', format='.2f'))
    style.show(shop_bars + bar_text, height=300)

with tab3:
    st.write('5 lunches for the week: best price per protein, but every day another bread and another topping.')
    plan = week_plan(df)
    if plan.empty:
        st.write('No lunch fits. Loosen the filters.')
    else:
        plan.insert(0, 'Day', ['Mon', 'Tue', 'Wed', 'Thu', 'Fri'][:len(plan)])
        st.dataframe(plan[['Day', 'shop', 'shopping', 'price_chf', 'protein_g', 'kcal']]
                     .rename(columns={'shop': 'Shop', 'shopping': 'Shopping', 'price_chf': 'CHF', 'protein_g': 'Protein g'}),
                     hide_index=True)
        a, b = st.columns(2)
        a.metric('Week at the till', f"CHF {plan['price_chf'].sum():.2f}")
        b.metric('Protein per day (average)', f"{plan['protein_g'].mean():.0f} g")
        if len(plan) < 5:
            st.caption('With these filters there are not enough different breads/toppings for 5 days.')

st.caption('Data: websites of Aldi, Lidl, Coop, Migros (Nov./Dec. 2026). Prices = till price of whole packs. '
           'Rules: at least 25 g protein, 400–1000 kcal (set by us).')
