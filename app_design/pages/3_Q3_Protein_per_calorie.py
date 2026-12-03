# Q3 - Protein per calorie: which products give the most protein for the fewest calories?
# same analysis as app/pages/3_Q3_Protein_per_calorie.py, only the look is different
import pandas as pd
import matplotlib.pyplot as plt
import streamlit as st

st.title("Q3: Protein per calorie")
st.write("Which products give the most protein for the fewest calories?")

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
choice = st.radio("Diet", ["all", "vegetarian (incl. vegan)", "vegan"], horizontal=True)
if choice == "vegetarian (incl. vegan)":
    df = df[df["diet"].isin(["vegetarian", "vegan"]) & df["real_values"]]  #only real values, a reference value would be a gamble
elif choice == "vegan":
    df = df[(df["diet"] == "vegan") & df["real_values"]]

#tie: real values first, then A-Z, so the result is always the same
top10 = df.sort_values(["protein_kcal_share", "real_values", "product"], ascending=[False, False, True]).head(10)
best = top10.iloc[0]

c1, c2, c3 = st.columns(3)
c1.metric("Best product", best["product"])
c2.metric("Calories from protein", f"{best['protein_share_pct']:.0f} %")
c3.metric(f"Protein per 100 g ({best['kcal_100g']:.0f} kcal)", f"{best['protein_100g']:.0f} g")

with st.container(border=True):
    st.subheader("Top 10")
    bar_colors = ["#444444"] + ["#b5b5b5"] * (len(top10) - 1)   #winner dark, the rest light gray
    fig, ax = plt.subplots(figsize=(9, 4.5))
    positions = range(len(top10))   #one place per row, so 2 products with the same name still get 2 bars
    ax.barh(positions, top10["protein_share_pct"], color=bar_colors)
    ax.set_yticks(positions, top10["product"] + " (" + top10["shop"] + ")")
    ax.invert_yaxis()   #best one on top
    ax.set_xlabel("% of calories from protein")
    ax.bar_label(ax.containers[0], fmt="%.0f %%", padding=3, color="#555555")
    fig.tight_layout()
    st.pyplot(fig)
    st.dataframe(top10[["shop", "product", "diet", "protein_100g", "kcal_100g", "protein_share_pct", "real_values"]],
                 column_config={"shop": "Shop", "product": "Product", "diet": "Diet",
                                "protein_100g": st.column_config.NumberColumn("Protein per 100 g", format="%.1f g"),
                                "kcal_100g": st.column_config.NumberColumn("kcal per 100 g", format="%d"),
                                "protein_share_pct": st.column_config.NumberColumn("% of kcal from protein", format="%d %%"),
                                "real_values": "Values from product page"},
                 hide_index=True)
