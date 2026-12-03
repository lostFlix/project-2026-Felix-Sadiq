# Q2 - Shop comparison: if I buy the same high-protein basket, which shop is the cheapest?
# same analysis as app/pages/2_Q2_Shop_comparison.py, only the look is different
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
cheapest = prices.idxmin(axis=1)     #cheapest shop for each product
common = prices.dropna()             #only products that all 4 shops sell, otherwise it's not fair
total = common.sum().sort_values()

#big numbers on top
c1, c2, c3 = st.columns(3)
c1.metric("Cheapest shop", total.index[0])
c2.metric("Basket total", f"CHF {total.iloc[0]:.2f}")
c3.metric(f"Cheaper than {total.index[1]}", f"CHF {total.iloc[1] - total.iloc[0]:.2f}")

with st.container(border=True):
    st.subheader(f"Basket total ({len(common)} products all shops sell)")
    colors = {"Aldi": "#444444", "Lidl": "#777777", "Migros": "#a5a5a5", "Coop": "#c8c8c8"}  #each shop keeps its own gray
    fig, ax = plt.subplots(figsize=(8, 3.8))
    ax.bar(total.index, total.values, color=[colors[s] for s in total.index], width=0.6)
    ax.bar_label(ax.containers[0], fmt="CHF %.2f", padding=3, color="#555555")
    ax.set_ylabel("CHF for 1 kg of each product")
    fig.tight_layout()
    st.pyplot(fig)
    st.caption("This is a sum of prices per kg, not a real shopping bill!!!")

left, right = st.columns([2, 1])
with left:
    with st.container(border=True):
        st.subheader("Median price per kg")
        st.dataframe(prices.style.format("{:.2f}", na_rep="–").highlight_min(axis=1, color="#dcdcdc"))  #cheapest shop per row in gray
with right:
    with st.container(border=True):
        st.subheader("Products won")
        st.dataframe(cheapest.value_counts().rename("products won"))
