# Q5 - Plant vs. animal protein: is plant protein cheaper than meat, fish and dairy?
# same analysis as app/pages/5_Q5_Plant_vs_animal.py (Sadiq), only the look is different
import altair as alt
import pandas as pd
import streamlit as st
import style

style.hero(5, "Plant vs. animal protein.",
           "Is plant protein (tofu, lentils, meat substitutes) cheaper than meat, fish and dairy?", style.TEAL)

df = pd.read_csv("data/processed/products_clean.csv")  # load the clean data
df = df[df["category"].isin(["tierisch", "pflanzlich"])]  # only animal and plant protein
df = df[df["promo"] == False]    # normal prices only, no promotions
df = df[df["joke"] == False]     # removing the dog food row
df = df.dropna(subset=["chf_per_100g_protein"])  # without a price per protein we can't compare
df["group"] = df["category"].map({"tierisch": "animal", "pflanzlich": "plant"})  # german -> english

names = {"thunfisch": "Tuna", "huelsenfruechte": "Lentils & beans", "eier": "Eggs",
         "haehnchenbrust": "Chicken breast", "poulet_aufschnitt": "Chicken cold cuts",
         "trutenbrust": "Turkey breast", "tofu": "Tofu", "rinderhack": "Minced beef",
         "fleischersatz": "Meat substitutes", "milchalternative": "Dairy alternatives",
         "schinken": "Ham", "lachs": "Salmon"}
df["product_en"] = df["product_type"].map(names)
table = (df.groupby(["group", "product_en"])["chf_per_100g_protein"].agg(["median", "size"]).reset_index()
         .rename(columns={"median": "chf_per_100g_protein", "size": "products"}).sort_values("chf_per_100g_protein"))

medians = df.groupby("group")["chf_per_100g_protein"].median()  # median price per group
plant = df[df["group"] == "plant"]
plant_no_legumes = plant[plant["product_type"] != "huelsenfruechte"]["chf_per_100g_protein"].median()  # plant without lentils and beans

style.kpis([
    ("Animal protein", f"CHF {medians['animal']:.2f}", "median per 100 g protein", style.BLUE),
    ("Plant protein", f"CHF {medians['plant']:.2f}", "median per 100 g protein", style.GREEN),
    ("Plant without lentils & beans", f"CHF {plant_no_legumes:.2f}", "median per 100 g protein", style.ORANGE),
])

group_colors = alt.Scale(domain=["animal", "plant"], range=[style.BLUE, style.GREEN])

with style.card("q5_1"):
    st.subheader("Median price per 100 g protein by product type")
    st.caption("Hover a bar for details. Click 'animal' or 'plant' in the legend to show only that group. "
               "Dashed lines = median of all animal / all plant products, dotted = plant without lentils & beans.")
    group_pick = alt.selection_point(fields=["group"], bind="legend")
    sel = style.hover("product_en")
    base = alt.Chart(table).encode(
        y=alt.Y("product_en:N", sort=None, title=None, axis=alt.Axis(labelFontSize=13, labelColor=style.INK, ticks=False)),
        x=alt.X("chf_per_100g_protein:Q", title="CHF per 100 g protein (median)"))
    bars = base.mark_bar(cornerRadiusEnd=9, height=22).encode(
        color=alt.Color("group:N", scale=group_colors, legend=alt.Legend(title=None, orient="top")),
        opacity=alt.when(group_pick & sel).then(alt.value(1)).when(group_pick).then(alt.value(0.45)).otherwise(alt.value(0.08)),
        tooltip=[alt.Tooltip("product_en:N", title="Product type"), alt.Tooltip("group:N", title="Group"),
                 alt.Tooltip("chf_per_100g_protein:Q", title="CHF per 100 g protein", format=".2f"),
                 alt.Tooltip("products:Q", title="Products")]).add_params(group_pick, sel)
    labels = base.mark_text(align="left", dx=7, fontSize=12, fontWeight=600, color=style.INK).encode(
        text=alt.Text("chf_per_100g_protein:Q", format=".2f"))
    lines = pd.DataFrame({"name": ["All animal", "All plant", "Plant without lentils & beans"],
                          "value": [medians["animal"], medians["plant"], plant_no_legumes],
                          "color": [style.BLUE, style.GREEN, style.GREEN],
                          "dash": ["dash", "dash", "dot"]})
    rules = alt.Chart(lines).mark_rule(strokeWidth=2).encode(
        x="value:Q",
        color=alt.Color("color:N", scale=None),
        strokeDash=alt.StrokeDash("dash:N", scale=alt.Scale(domain=["dash", "dot"], range=[[6, 4], [2, 3]]), legend=None),
        tooltip=[alt.Tooltip("name:N", title="Median"), alt.Tooltip("value:Q", title="CHF per 100 g protein", format=".2f")])
    style.show(bars + labels + rules, height=460)
