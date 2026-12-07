# Q6 - Organic premium: how much more do you pay for organic protein?
# same analysis as app/pages/6_Q6_Organic_premium.py (Sadiq), only the look is different
import altair as alt
import pandas as pd
import streamlit as st
import style

style.hero(6, "How much more does organic cost?",
           "Organic vs. normal price inside the same product type, so we never compare tofu with salmon.", style.PURPLE)

df = pd.read_csv("data/processed/products_clean.csv")
df = df[df["category"].isin(["milch", "tierisch", "pflanzlich", "high_protein"])]  # only protein categories
df = df[df["promo"] == False]  # normal prices only, no promotions
df = df[df["joke"] == False]   # removes dog food row
df = df.dropna(subset=["price_per_kg"])  # removes rows without price per kg
df["bio"] = df["product"].str.contains(r"\bbio\b|alnatura|naturaplan|taifun|demeter", case=False)  # organic name or brand

counts = df.groupby(["product_type", "bio"]).size().unstack(fill_value=0)  # organic and normal products per type
types = counts[(counts[True] >= 10) & (counts[False] >= 10)].index  # at least 10 organic and 10 normal
compare = df[df["product_type"].isin(types)]

premium = compare.groupby(["product_type", "bio"])["price_per_kg"].median().unstack()  # median price per kg side by side
premium.columns = ["normal", "organic"]
premium["premium_pct"] = ((premium["organic"] / premium["normal"] - 1) * 100).round(0)  # how many % more organic costs
names = {"eier": "Eggs", "huelsenfruechte": "Lentils & beans", "joghurt": "Yogurt", "rinderhack": "Minced beef", "tofu": "Tofu"}
premium.index = premium.index.map(names)
premium = premium.sort_values("premium_pct").round(2)
premium["label"] = "+" + premium["premium_pct"].astype(int).astype(str) + " %"   #text next to the bars

top, low = premium.iloc[-1], premium.iloc[0]
style.kpis([
    ("Biggest premium", f"+{top['premium_pct']:.0f} %", f"{premium.index[-1]}: CHF {top['normal']:.2f} -> {top['organic']:.2f} per kg", style.PINK),
    ("Smallest premium", f"+{low['premium_pct']:.0f} %", f"{premium.index[0]}: CHF {low['normal']:.2f} -> {low['organic']:.2f} per kg", style.GREEN),
    ("Product types compared", f"{len(premium)}", "at least 10 organic and 10 normal each", style.PURPLE),
])

long = premium.reset_index(names="type").melt(id_vars=["type", "premium_pct", "label"], value_vars=["normal", "organic"],
                                              var_name="kind", value_name="price_per_kg")
order = list(premium.index)
kind_colors = alt.Scale(domain=["normal", "organic"], range=["#AEAEB2", style.GREEN])
tooltip = [alt.Tooltip("type:N", title="Product type"), alt.Tooltip("kind:N", title="Price"),
           alt.Tooltip("price_per_kg:Q", title="CHF per kg (median)", format=".2f"),
           alt.Tooltip("premium_pct:Q", title="Organic premium %", format=".0f")]

with style.card("q6_1"):
    st.subheader("Normal vs. organic price by product type")
    st.caption("Gray dot = normal, green dot = organic, the line in between is the extra you pay. Hover for details.")
    sel = style.hover("type")
    y = alt.Y("type:N", sort=order, title=None, axis=alt.Axis(labelFontSize=14, labelColor=style.INK, labelFontWeight=600, ticks=False))
    line = alt.Chart(premium.reset_index(names="type")).mark_rule(strokeWidth=6, color="#D1F2DC", strokeCap="round").encode(
        y=y, x=alt.X("normal:Q", title="Median price in CHF per kg"), x2="organic:Q")
    dots = alt.Chart(long).mark_circle(size=320, stroke="white", strokeWidth=2).encode(
        y=y, x="price_per_kg:Q",
        color=alt.Color("kind:N", scale=kind_colors, legend=alt.Legend(title=None, orient="top")),
        opacity=alt.condition(sel, alt.value(1), alt.value(0.3)),
        tooltip=tooltip).add_params(sel)
    tag = alt.Chart(premium.reset_index(names="type")).mark_text(align="left", dx=16, fontSize=13, fontWeight=700, color=style.GREEN).encode(
        y=y, x="organic:Q", text="label:N")
    style.show(line + dots + tag, height=320)

with style.card("q6_2"):
    st.subheader("Organic premium in %")
    sel2 = style.hover("type")
    base = alt.Chart(premium.reset_index(names="type")).encode(
        x=alt.X("type:N", sort=order, title=None, axis=alt.Axis(labelFontSize=14, labelColor=style.INK, labelAngle=0, ticks=False)),
        y=alt.Y("premium_pct:Q", title="% more for organic"))
    bars = base.mark_bar(cornerRadiusTopLeft=12, cornerRadiusTopRight=12, width=70).encode(
        color=alt.Color("premium_pct:Q", scale=alt.Scale(range=["#A8E6B9", style.GREEN, style.PURPLE]), legend=None),
        opacity=alt.condition(sel2, alt.value(1), alt.value(0.35)),
        tooltip=[alt.Tooltip("type:N", title="Product type"), alt.Tooltip("normal:Q", title="Normal CHF/kg", format=".2f"),
                 alt.Tooltip("organic:Q", title="Organic CHF/kg", format=".2f"),
                 alt.Tooltip("premium_pct:Q", title="Premium %", format=".0f")]).add_params(sel2)
    text = base.mark_text(dy=-12, fontSize=15, fontWeight=700, color=style.INK).encode(text="label:N")
    style.show(bars + text, height=320)
    st.caption("Only product types with at least 10 organic and 10 normal products are compared.")
