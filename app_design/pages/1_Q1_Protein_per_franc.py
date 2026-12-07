# Q1 - Protein per franc: which product gives me 100 g protein for the least money?
# same analysis as app/pages/1_Q1_Protein_per_franc.py, only the look is different
import altair as alt
import pandas as pd
import streamlit as st
import style

style.hero(1, "Protein per franc.", "Which product gives me 100 g protein for the least money?", style.BLUE)

df = pd.read_csv("data/processed/products_clean.csv")

protein_cats = ["milch", "tierisch", "pflanzlich", "high_protein"]
df = df[df["category"].isin(protein_cats)]   #only protein foods, no bread, fruit, veggies
df = df[df["joke"] == False]                  #remove the dog food (joke)
df = df[df["promo"] == False]                 #normal prices only, no products on sale
df = df.dropna(subset=["protein_100g", "price_chf"])  #kick out rows where protein or price is missing

#german product types -> english for the website
types_en = {"haehnchenbrust": "Chicken breast", "trutenbrust": "Turkey breast", "poulet_aufschnitt": "Chicken cold cuts",
            "schinken": "Ham", "rinderhack": "Minced beef", "thunfisch": "Tuna", "lachs": "Salmon", "eier": "Eggs",
            "tofu": "Tofu", "huelsenfruechte": "Lentils & beans", "fleischersatz": "Meat substitutes",
            "milchalternative": "Dairy alternatives", "magerquark": "Low-fat quark", "quark": "Quark",
            "skyr": "Skyr", "joghurt": "Yogurt", "huettenkaese": "Cottage cheese", "mozzarella": "Mozzarella",
            "light_mozzarella": "Light mozzarella", "feta": "Feta", "parmesan": "Parmesan",
            "emmentaler": "Emmentaler", "gruyere": "Gruyere", "proteinshake": "Protein shake",
            "emmentaler_reib": "Emmentaler (grated)", "emmentaler_scheiben": "Emmentaler (slices)",
            "emmentaler_schmelz": "Emmentaler (processed)", "gruyere_reib": "Gruyere (grated)",
            "gruyere_scheiben": "Gruyere (slices)", "gruyere_schmelz": "Gruyere (processed)",
            "gruyere_wuerfel": "Gruyere (cubes)",
            "high_protein": "High protein products"}
df["type"] = df["product_type"].map(types_en).fillna(df["product_type"])
df["shop"] = df["store"].str.capitalize()

#dry lentils/beans always win, but you have to cook them first and we want an easy lunch with no cooking
dry = (df["product_type"] == "huelsenfruechte") & (df["protein_100g"] > 15)
ready_only = st.toggle("Only ready to eat (without dry lentils & beans)", value=True)
if ready_only:
    df = df[~dry]   # ~ makes "not"

top10 = df.sort_values("chf_per_100g_protein").head(10).reset_index(drop=True)
best = top10.iloc[0]   #the winner = first row

style.kpis([
    ("Cheapest protein", best["product"], f"{best['shop']} · {best['type']}", style.SHOP_COLORS[best["shop"]]),
    ("CHF per 100 g protein", f"{best['chf_per_100g_protein']:.2f}", "lower = better", style.BLUE),
    ("Price per pack", f"CHF {best['price_chf']:.2f}", f"{best['package_g']:.0f} g pack", style.INK),
    ("Products compared", f"{len(df)}", "after all filters", style.GRAY),
])

tooltip = [alt.Tooltip("product:N", title="Product"), alt.Tooltip("shop:N", title="Shop"),
           alt.Tooltip("type:N", title="Type"), alt.Tooltip("package_g:Q", title="Pack (g)", format=".0f"),
           alt.Tooltip("price_chf:Q", title="Price per pack (CHF)", format=".2f"),
           alt.Tooltip("protein_100g:Q", title="Protein per 100 g", format=".1f"),
           alt.Tooltip("chf_per_100g_protein:Q", title="CHF per 100 g protein", format=".2f")]

with style.card("q1_1"):
    st.subheader("Top 10 cheapest protein")
    st.caption("Move the mouse over a bar for all details. Color = shop.")
    top10["label"] = (top10.index + 1).astype(str) + ".  " + top10["product"]   #rank in front, so 2 equal names stay 2 bars
    sel = style.hover("label")
    base = alt.Chart(top10).encode(
        y=alt.Y("label:N", sort=None, title=None, axis=alt.Axis(labelLimit=330, labelFontSize=13, labelColor=style.INK, ticks=False)),
        x=alt.X("chf_per_100g_protein:Q", title="CHF per 100 g protein"))
    bars = base.mark_bar(cornerRadiusEnd=9, height=24).encode(
        color=alt.Color("shop:N", scale=style.shop_scale(), legend=alt.Legend(title=None, orient="top")),
        opacity=alt.condition(sel, alt.value(1), alt.value(0.3)),
        tooltip=tooltip).add_params(sel)
    labels = base.mark_text(align="left", dx=7, fontSize=13, fontWeight=600, color=style.INK).encode(
        text=alt.Text("chf_per_100g_protein:Q", format=".2f"))
    style.show(bars + labels, height=400)
    cols = ["shop", "product", "type", "package_g", "price_chf", "protein_100g", "chf_per_100g_protein"]
    table_style = {"shop": "Shop", "product": "Product", "type": "Type",
                   "package_g": st.column_config.NumberColumn("Pack", format="%d g"),
                   "price_chf": st.column_config.NumberColumn("Price per pack", format="CHF %.2f"),
                   "protein_100g": st.column_config.NumberColumn("Protein per 100 g", format="%.1f g"),
                   "chf_per_100g_protein": st.column_config.NumberColumn("CHF per 100 g protein", format="%.2f")}
    with st.expander("Show as table"):
        st.dataframe(top10[cols], column_config=table_style, hide_index=True)

with style.card("q1_2"):
    st.subheader("Every product at a glance")
    st.caption("Shift + scroll to zoom, drag to move, double click to reset. Click a shop in the legend to show only that shop.")
    shop_pick = alt.selection_point(fields=["shop"], bind="legend")
    dots = alt.Chart(df).mark_circle(size=85, stroke="white", strokeWidth=0.8).encode(
        x=alt.X("protein_100g:Q", title="Protein per 100 g"),
        y=alt.Y("chf_per_100g_protein:Q", title="CHF per 100 g protein (log scale)", scale=alt.Scale(type="log")),
        color=alt.Color("shop:N", scale=style.shop_scale(), legend=alt.Legend(title=None, orient="top")),
        opacity=alt.condition(shop_pick, alt.value(0.8), alt.value(0.05)),
        tooltip=tooltip).add_params(shop_pick).add_params(style.zoom())
    style.show(dots, height=430)

with style.card("q1_3"):
    st.subheader("Cheapest product of each type")
    #first sort, then keep only the first (= cheapest) row of each type
    best_per_type = df.sort_values("chf_per_100g_protein").drop_duplicates(subset="product_type")
    sel2 = style.hover("type")
    type_bars = alt.Chart(best_per_type).mark_bar(cornerRadiusEnd=8, height=16).encode(
        y=alt.Y("type:N", sort="x", title=None, axis=alt.Axis(labelLimit=260, labelColor=style.INK, ticks=False)),
        x=alt.X("chf_per_100g_protein:Q", title="CHF per 100 g protein"),
        color=alt.Color("shop:N", scale=style.shop_scale(), legend=alt.Legend(title=None, orient="top")),
        opacity=alt.condition(sel2, alt.value(1), alt.value(0.3)),
        tooltip=tooltip).add_params(sel2)
    style.show(type_bars, height=max(260, 24 * len(best_per_type)))
    with st.expander("Show as table"):
        st.dataframe(best_per_type[cols], column_config=table_style, hide_index=True)
