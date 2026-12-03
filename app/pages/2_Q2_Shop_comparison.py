# Q2 - Shop comparison: if I buy the same high-protein basket, which shop is the cheapest?
# same steps as notebooks/q2_basket.ipynb
import pandas as pd
import matplotlib.pyplot as plt
import streamlit as st

st.title("Q2: Shop comparison")
st.write("If I buy the same high-protein basket, which shop is the cheapest?")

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
st.subheader("Median price per kg, product x shop")
st.dataframe(prices)

#which shop is the cheapest for each product, and how often does each shop win
cheapest = prices.idxmin(axis=1)
st.subheader("Cheapest shop per product")
st.dataframe(cheapest.value_counts().rename("products won"))

#basket total: only products that all 4 shops sell, otherwise it's not fair
common = prices.dropna()
total = common.sum().sort_values()
st.subheader(f"Basket total ({len(common)} products all shops sell)")

colors = {"Aldi": "blue", "Lidl": "darkblue", "Migros": "orange", "Coop": "red"}  #each shop keeps its own colour
plt.figure(figsize=(7, 4))
plt.bar(total.index, total.values, color=[colors[s] for s in total.index])
plt.ylabel("CHF for 1 kg of each product")
plt.title("High-protein basket, median kilo price")
st.pyplot(plt.gcf())

st.metric("Cheapest shop", total.index[0], f"CHF {total.iloc[1] - total.iloc[0]:.2f} cheaper than {total.index[1]}",
          delta_color="off")
st.caption("This is a sum of prices per kg, not a real shopping bill. Check in the notebook: if we leave out "
           "any one product, Aldi still wins. Aldi and Lidl have only 1-2 rows for some products.")
