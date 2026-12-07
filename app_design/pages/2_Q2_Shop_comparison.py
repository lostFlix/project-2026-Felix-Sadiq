# Q2 - Shop comparison: if I buy the same high-protein basket, which shop is the cheapest?
# same analysis as app/pages/2_Q2_Shop_comparison.py, only the look is different
import altair as alt
import pandas as pd
import streamlit as st
import style

style.hero(2, "Shop comparison.", "If I buy the same high-protein basket, which shop is the cheapest?", style.ORANGE)

df = pd.read_csv("data/processed/products_clean.csv")
df = df[df["basket_item"].notna()]  #only the products in our basket
df = df[df["promo"] == False]       #no products on sale
df = df[df["joke"] == False]        #no dog food
df = df.dropna(subset=["price_per_kg"])  #without price per kg we can't compare

#german basket names -> english for the website
basket_en = {"Proteinshake": "Protein shake", "Gruyere (Stueck)": "Gruyere (piece)", "Huettenkaese": "Cottage cheese",
             "Magerquark": "Low-fat quark", "Skyr": "Skyr", "Fleischalternative": "Meat substitute", "Tofu": "Tofu",
             "Eier Freiland 10er": "Free-range eggs (10)", "Huehnchenbrustfilet": "Chicken breast fillet",
             "Gefluegel-Aufschnitt": "Poultry cold cuts", "Rinderhack": "Minced beef", "Thunfisch naturel": "Tuna (in water)"}
df["item"] = df["basket_item"].map(basket_en).fillna(df["basket_item"])
df["shop"] = df["store"].str.capitalize()

#median price per kg for each product (rows) and each shop (columns)
prices = df.pivot_table(index="item", columns="shop", values="price_per_kg", aggfunc="median").round(2)
cheapest = prices.idxmin(axis=1)     #cheapest shop for each product
common = prices.dropna()             #only products that all 4 shops sell, otherwise it's not fair
total = common.sum().sort_values()

style.kpis([
    ("Cheapest shop", total.index[0], f"basket of {len(common)} products", style.SHOP_COLORS[total.index[0]]),
    ("Basket total", f"CHF {total.iloc[0]:.2f}", "1 kg of each product", style.INK),
    (f"Cheaper than {total.index[1]}", f"CHF {total.iloc[1] - total.iloc[0]:.2f}", "second place", style.SHOP_COLORS[total.index[1]]),
    ("Most expensive", total.index[-1], f"CHF {total.iloc[-1]:.2f}", style.SHOP_COLORS[total.index[-1]]),
])

with style.card("q2_1"):
    st.subheader(f"Basket total ({len(common)} products all shops sell)")
    st.caption("This is a sum of prices per kg, not a real shopping bill!!!")
    tot = total.rename("total").reset_index()
    tot["diff"] = tot["total"] - tot["total"].min()
    sel = style.hover("shop")
    base = alt.Chart(tot).encode(x=alt.X("shop:N", sort=None, title=None,
                                         axis=alt.Axis(labelFontSize=15, labelColor=style.INK, labelFontWeight=600, labelAngle=0, ticks=False)),
                                 y=alt.Y("total:Q", title="CHF for 1 kg of each product"))
    bars = base.mark_bar(cornerRadiusTopLeft=14, cornerRadiusTopRight=14, width=90).encode(
        color=alt.Color("shop:N", scale=style.shop_scale(), legend=None),
        opacity=alt.condition(sel, alt.value(1), alt.value(0.35)),
        tooltip=[alt.Tooltip("shop:N", title="Shop"), alt.Tooltip("total:Q", title="Basket (CHF)", format=".2f"),
                 alt.Tooltip("diff:Q", title="More than the cheapest (CHF)", format=".2f")]).add_params(sel)
    text = base.mark_text(dy=-12, fontSize=15, fontWeight=700, color=style.INK).encode(text=alt.Text("total:Q", format=".2f"))
    style.show(bars + text, height=360)

with style.card("q2_2"):
    st.subheader("Price map: every product in every shop")
    st.caption("Median price per kg. Green = cheapest shop for this product, red = far above the cheapest. Hover a field for details.")
    long = prices.reset_index().melt(id_vars="item", var_name="shop", value_name="price_per_kg").dropna()
    long["above_pct"] = (long["price_per_kg"] / long.groupby("item")["price_per_kg"].transform("min") - 1) * 100
    sel2 = style.hover("item")
    base2 = alt.Chart(long).encode(
        x=alt.X("shop:N", title=None, sort=["Aldi", "Lidl", "Migros", "Coop"],
                axis=alt.Axis(orient="top", labelFontSize=14, labelColor=style.INK, labelFontWeight=600, labelAngle=0, ticks=False)),
        y=alt.Y("item:N", title=None, axis=alt.Axis(labelFontSize=13, labelColor=style.INK, ticks=False)))
    cells = base2.mark_rect(cornerRadius=10, stroke="white", strokeWidth=4).encode(
        color=alt.Color("above_pct:Q", title="% above cheapest",
                        scale=alt.Scale(domain=[0, 50, 150], range=["#34C759", "#FFD60A", "#FF453A"], clamp=True)),
        opacity=alt.condition(sel2, alt.value(1), alt.value(0.45)),
        tooltip=[alt.Tooltip("item:N", title="Product"), alt.Tooltip("shop:N", title="Shop"),
                 alt.Tooltip("price_per_kg:Q", title="CHF per kg", format=".2f"),
                 alt.Tooltip("above_pct:Q", title="% above cheapest", format=".0f")]).add_params(sel2)
    nums = base2.mark_text(fontSize=13, fontWeight=600, color=style.INK).encode(text=alt.Text("price_per_kg:Q", format=".2f"))
    style.show(cells + nums, height=48 * long["item"].nunique())
    st.caption("Empty field = this shop doesn't sell the product (not counted in the basket total).")

left, right = st.columns([3, 2])
with left:
    with style.card("q2_3"):
        st.subheader("Products won")
        st.caption("In how many products each shop is the cheapest.")
        won = cheapest.value_counts().rename("won").reset_index()
        won.columns = ["shop", "won"]
        sel3 = style.hover("shop")
        donut = alt.Chart(won).mark_arc(innerRadius=78, cornerRadius=8, padAngle=0.025).encode(
            theta=alt.Theta("won:Q"),
            color=alt.Color("shop:N", scale=style.shop_scale(), legend=alt.Legend(title=None, orient="right")),
            opacity=alt.condition(sel3, alt.value(1), alt.value(0.35)),
            tooltip=[alt.Tooltip("shop:N", title="Shop"), alt.Tooltip("won:Q", title="Products won")]).add_params(sel3)
        style.show(donut, height=280)
with right:
    with style.card("q2_4"):
        st.subheader("Median price per kg")
        st.dataframe(prices.style.format("{:.2f}", na_rep="–").highlight_min(axis=1, color="#D7F5DF"))  #cheapest shop per row in green
