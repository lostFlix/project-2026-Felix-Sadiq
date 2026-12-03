# Q1 - Protein per franc: which product gives me 100 g protein for the least money?
# same analysis as app/pages/1_Q1_Protein_per_franc.py, only the look is different
import pandas as pd
import matplotlib.pyplot as plt
import streamlit as st

st.title("Q1: Protein per franc")
st.write("Which product gives me 100 g protein for the least money?")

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

top10 = df.sort_values("chf_per_100g_protein").head(10)
best = top10.iloc[0]   #the winner = first row

#3 big numbers on top
c1, c2, c3 = st.columns(3)
c1.metric("Cheapest protein", best["product"])
c2.metric("CHF per 100 g protein", f"{best['chf_per_100g_protein']:.2f}")
c3.metric(f"Price per pack ({best['shop']}, {best['package_g']:.0f} g)", f"CHF {best['price_chf']:.2f}")

cols = ["shop", "product", "type", "package_g", "price_chf", "protein_100g", "chf_per_100g_protein"]
#nicer column names and numbers with 2 decimals
table_style = {"shop": "Shop", "product": "Product", "type": "Type",
               "package_g": st.column_config.NumberColumn("Pack", format="%d g"),
               "price_chf": st.column_config.NumberColumn("Price per pack", format="CHF %.2f"),
               "protein_100g": st.column_config.NumberColumn("Protein per 100 g", format="%.1f g"),
               "chf_per_100g_protein": st.column_config.NumberColumn("CHF per 100 g protein", format="%.2f")}

with st.container(border=True):
    st.subheader("Top 10 cheapest protein")
    labels = top10["product"] + " (" + top10["shop"] + ", CHF " + top10["price_chf"].map("{:.2f}".format) + " per pack)"
    bar_colors = ["#444444"] + ["#b5b5b5"] * (len(top10) - 1)   #winner dark, the rest light gray
    fig, ax = plt.subplots(figsize=(9, 4.5))
    ax.barh(labels, top10["chf_per_100g_protein"], color=bar_colors)
    ax.invert_yaxis()   #so the cheapest is on top
    ax.set_xlabel("CHF per 100 g protein")
    ax.bar_label(ax.containers[0], fmt="%.2f", padding=3, color="#555555")   #number next to each bar
    fig.tight_layout()
    st.pyplot(fig)
    st.dataframe(top10[cols], column_config=table_style, hide_index=True)

with st.container(border=True):
    st.subheader("Cheapest product of each type")
    #first sort, then keep only the first (= cheapest) row of each type
    best_per_type = df.sort_values("chf_per_100g_protein").drop_duplicates(subset="product_type")
    st.dataframe(best_per_type[cols], column_config=table_style, hide_index=True)
