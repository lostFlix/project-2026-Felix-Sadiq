# Q3 - Protein per calorie: which products give the most protein for the fewest calories?
# same steps as notebooks/q3_protein_per_kcal.ipynb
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

st.subheader("Top 10")
st.dataframe(top10[["shop", "product", "diet", "protein_100g", "kcal_100g", "protein_share_pct", "real_values"]]
             .rename(columns={"shop": "Shop", "product": "Product", "diet": "Diet", "protein_100g": "Protein per 100 g",
                              "kcal_100g": "kcal per 100 g", "protein_share_pct": "% of kcal from protein",
                              "real_values": "Values from product page"}), hide_index=True)

plt.figure(figsize=(8, 5))
positions = range(len(top10))   #one place per row, so 2 products with the same name still get 2 bars
plt.barh(positions, top10["protein_share_pct"], color="gray")
plt.yticks(positions, top10["product"] + " (" + top10["shop"] + ")")
plt.gca().invert_yaxis()   #best one on top
plt.xlabel("% of calories from protein")
plt.title("Most protein per calorie (top 10)")
plt.tight_layout()
st.pyplot(plt.gcf())

st.caption("Without a filter the top 10 are only chicken, turkey and tuna. Lentils are high in protein per gram, "
           "but they also have a lot of carbs, so they are not on top here. "
           "For vegetarian/vegan we only use products with values from the product page.")
