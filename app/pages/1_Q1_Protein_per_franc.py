# Q1 - Protein per franc: which product gives me 100 g protein for the least money?
# same steps as notebooks/q1_protein_price.ipynb
import pandas as pd
import matplotlib.pyplot as plt
import streamlit as st

st.title("Q1: Protein per franc")
st.write("Which product gives me 100 g protein for the least money? (lower = better)")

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

cols = ["shop", "product", "type", "package_g", "price_chf", "protein_100g", "chf_per_100g_protein"]
names = {"shop": "Shop", "product": "Product", "type": "Type", "package_g": "Pack (g)", "price_chf": "Price CHF",
         "protein_100g": "Protein per 100 g", "chf_per_100g_protein": "CHF per 100 g protein"}

st.subheader("Top 10 cheapest protein")
top10 = df.sort_values("chf_per_100g_protein").head(10)
st.dataframe(top10[cols].rename(columns=names), hide_index=True)

labels = top10["product"] + " (" + top10["shop"] + ")"
plt.figure(figsize=(8, 5))
plt.barh(labels, top10["chf_per_100g_protein"])
plt.gca().invert_yaxis()   #so the cheapest is on top
plt.xlabel("CHF per 100 g protein")
plt.title("Cheapest protein (top 10)")
plt.tight_layout()
st.pyplot(plt.gcf())

st.subheader("Cheapest product of each type")
#first sort, then keep only the first (= cheapest) row of each type
best_per_type = df.sort_values("chf_per_100g_protein").drop_duplicates(subset="product_type")
st.dataframe(best_per_type[cols].rename(columns=names), hide_index=True)

st.caption("Product types come from keywords in the product name, so a few rows can be wrong. "
           "Lidl/Aldi protein values are mostly reference values per product type.")
