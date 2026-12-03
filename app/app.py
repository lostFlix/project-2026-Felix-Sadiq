# app.py - start page of the Protein Lunch Finder
# start from the repo root:  streamlit run app/app.py
# every question has its own page in app/pages/ (streamlit shows them in the sidebar)
import streamlit as st

st.set_page_config(page_title="Protein Lunch Finder", layout="wide")

st.title("Protein Lunch Finder")
st.write("Where in Zurich do I get the cheapest protein for my lunch? "
         "We compare Aldi, Lidl, Coop and Migros.")

st.subheader("Our questions (one page each, see sidebar)")
st.markdown("""
1. **Protein per franc:** which product gives me 100 g protein for the least money?
2. **Shop comparison:** if I buy the same high-protein basket, which shop is the cheapest?
3. **Protein per calorie:** which products give the most protein for the fewest calories?
4. **Build your lunch:** which ready-to-eat lunch (bread + topping + side + fruit) gives me at least 25 g protein for little money?
5. **Plant vs. animal:** is plant protein cheaper than meat, fish and dairy?
6. **Organic premium:** how much more do you pay for organic protein?
""")

st.subheader("Data")
st.markdown("""
- Prices scraped from the websites of Aldi, Lidl, Coop and Migros (25.11.2026), 1682 products after cleaning.
- Nutrition from the Migros/Coop product pages. Lidl and Aldi don't show nutrition online,
  so for them we mostly use reference values per product type (Swiss food database BLV).
- So price questions are fair for all 4 shops, protein questions are only really fair for Migros vs. Coop.
- We use the median for group comparisons, because a few very expensive products would pull the mean up.
""")
st.caption("Felix & Sadiq, Data Analysis with Python, UZH HS26")
