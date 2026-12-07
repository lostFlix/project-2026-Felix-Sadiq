# Q3 - Protein per calorie: which products give the most protein for the fewest calories?
# same analysis as app/pages/3_Q3_Protein_per_calorie.py, only the look is different
import altair as alt
import pandas as pd
import streamlit as st
import style

style.hero(3, "Protein per calorie.", "Which products give the most protein for the fewest calories?", style.GREEN)

df = pd.read_csv("data/processed/products_clean.csv")
protein_cats = ["milch", "tierisch", "pflanzlich", "high_protein"]
df = df[df["category"].isin(protein_cats)]      #only protein foods, same as in Q1
df = df[df["joke"] == False]                    #no dog food
df = df[df["promo"] == False]                   #normal prices only
df = df.dropna(subset=["protein_100g", "kcal_100g"])    #we need both numbers for the share
df = df[df["kcal_100g"] > 0]                    #no division by 0
#same product in different pack sizes has the same nutrition -> only keep it once
df = df.drop_duplicates(subset=["store", "product", "kcal_100g", "protein_100g"]).copy()

#True = values from the product page, False = reference value for the product type (Aldi + Lidl mostly)
df["real_values"] = ~df["nutrition_source"].str.startswith(("reference", "unknown", "none"))

#diet label: the strictest one that fits
meat_fish = ["haehnchenbrust", "trutenbrust", "poulet_aufschnitt", "thunfisch", "lachs", "schinken", "rinderhack"]
df["diet"] = "vegetarian"
vegan_rows = df["vegan"] | (df["product_type"] == "huelsenfruechte") | df["product"].str.contains("tempeh", case=False)
df.loc[vegan_rows, "diet"] = "vegan"
df.loc[df["product_type"].isin(meat_fish), "diet"] = "meat/fish"

df["shop"] = df["store"].str.capitalize()
df["protein_share_pct"] = (df["protein_kcal_share"] * 100).round(0)

#user picks the diet, vegan is also vegetarian
choice = st.segmented_control("Diet", ["all", "vegetarian (incl. vegan)", "vegan"], default="all")
choice = choice or "all"   #if you click the chosen one again it's empty -> back to all
if choice == "vegetarian (incl. vegan)":
    df = df[df["diet"].isin(["vegetarian", "vegan"]) & df["real_values"]]  #only real values, a reference value would be a gamble
elif choice == "vegan":
    df = df[(df["diet"] == "vegan") & df["real_values"]]

#tie: real values first, then A-Z, so the result is always the same
top10 = df.sort_values(["protein_kcal_share", "real_values", "product"], ascending=[False, False, True]).head(10).reset_index(drop=True)
best = top10.iloc[0]

style.kpis([
    ("Best product", best["product"], f"{best['shop']} · {best['diet']}", style.SHOP_COLORS[best["shop"]]),
    ("Calories from protein", f"{best['protein_share_pct']:.0f} %", "share of all kcal", style.GREEN),
    ("Protein per 100 g", f"{best['protein_100g']:.0f} g", f"{best['kcal_100g']:.0f} kcal per 100 g", style.INK),
    ("Products compared", f"{len(df)}", choice, style.GRAY),
])

diet_colors = alt.Scale(domain=["meat/fish", "vegetarian", "vegan"], range=[style.PINK, style.ORANGE, style.GREEN])
tooltip = [alt.Tooltip("product:N", title="Product"), alt.Tooltip("shop:N", title="Shop"),
           alt.Tooltip("diet:N", title="Diet"), alt.Tooltip("protein_100g:Q", title="Protein per 100 g", format=".1f"),
           alt.Tooltip("kcal_100g:Q", title="kcal per 100 g", format=".0f"),
           alt.Tooltip("protein_share_pct:Q", title="% of kcal from protein", format=".0f"),
           alt.Tooltip("real_values:N", title="Values from product page")]

with style.card("q3_1"):
    st.subheader("Top 10")
    st.caption("Move the mouse over a bar for all details. Color = shop.")
    top10["label"] = (top10.index + 1).astype(str) + ".  " + top10["product"] + " (" + top10["shop"] + ")"
    sel = style.hover("label")
    base = alt.Chart(top10).encode(
        y=alt.Y("label:N", sort=None, title=None, axis=alt.Axis(labelLimit=380, labelFontSize=13, labelColor=style.INK, ticks=False)),
        x=alt.X("protein_share_pct:Q", title="% of calories from protein", scale=alt.Scale(domain=[0, 105])))
    bars = base.mark_bar(cornerRadiusEnd=9, height=24).encode(
        color=alt.Color("shop:N", scale=style.shop_scale(), legend=alt.Legend(title=None, orient="top")),
        opacity=alt.condition(sel, alt.value(1), alt.value(0.3)),
        tooltip=tooltip).add_params(sel)
    labels = base.mark_text(align="left", dx=7, fontSize=13, fontWeight=600, color=style.INK).encode(
        text=alt.Text("protein_share_pct:Q", format=".0f"))
    style.show(bars + labels, height=400)

with style.card("q3_2"):
    st.subheader("Protein vs. calories")
    st.caption("Every dot is a product. The steeper the line, the more of the calories come from protein. "
               "Shift + scroll to zoom, drag to move, click a diet in the legend to show only that one.")
    diet_pick = alt.selection_point(fields=["diet"], bind="legend")
    dots = alt.Chart(df).mark_circle(size=85, stroke="white", strokeWidth=0.8).encode(
        x=alt.X("kcal_100g:Q", title="kcal per 100 g"),
        y=alt.Y("protein_100g:Q", title="Protein per 100 g"),
        color=alt.Color("diet:N", scale=diet_colors, legend=alt.Legend(title=None, orient="top")),
        opacity=alt.condition(diet_pick, alt.value(0.8), alt.value(0.05)),
        tooltip=tooltip).add_params(diet_pick).add_params(style.zoom())
    #helper lines: protein = share * kcal / 4  (1 g protein = 4 kcal)
    max_kcal = float(df["kcal_100g"].max())
    max_protein = float(df["protein_100g"].max())
    rows = []
    for s in [25, 50, 75, 100]:
        k_end = min(max_kcal, max_protein * 4 / (s / 100))   #line stops at the top or at the right side of the chart
        rows += [{"share": f"{s} %", "kcal_100g": 0, "protein_100g": 0},
                 {"share": f"{s} %", "kcal_100g": k_end, "protein_100g": s / 100 * k_end / 4}]
    lines = pd.DataFrame(rows)
    guide = alt.Chart(lines).mark_line(strokeDash=[4, 4], color="#C7C7CC", strokeWidth=1.2).encode(
        x="kcal_100g:Q", y="protein_100g:Q", detail="share:N")
    guide_text = alt.Chart(lines[lines["kcal_100g"] > 0]).mark_text(align="right", dx=-4, dy=-6, color=style.GRAY, fontSize=11).encode(
        x="kcal_100g:Q", y="protein_100g:Q", text="share:N")
    style.show(guide + guide_text + dots, height=440)

with st.expander("Show top 10 as table"):
    st.dataframe(top10[["shop", "product", "diet", "protein_100g", "kcal_100g", "protein_share_pct", "real_values"]],
                 column_config={"shop": "Shop", "product": "Product", "diet": "Diet",
                                "protein_100g": st.column_config.NumberColumn("Protein per 100 g", format="%.1f g"),
                                "kcal_100g": st.column_config.NumberColumn("kcal per 100 g", format="%d"),
                                "protein_share_pct": st.column_config.NumberColumn("% of kcal from protein", format="%d %%"),
                                "real_values": "Values from product page"},
                 hide_index=True)
