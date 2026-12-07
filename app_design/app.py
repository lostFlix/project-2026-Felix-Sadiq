# app_design/app.py - the AI design copy of our website (our own version is in app/)
# start from the repo root:  streamlit run app_design/app.py
# this file sets the look (style.py) and builds the menu, the analysis on every page is the same as in app/
import streamlit as st
import style

st.set_page_config(page_title="Protein Lunch Finder", layout="wide")
style.apply_css()

st.sidebar.markdown("### Protein Lunch Finder")
st.sidebar.caption("Where in Zurich do I get the cheapest protein for my lunch? Aldi, Lidl, Coop and Migros compared.")

pages = [st.Page("pages/1_Q1_Protein_per_franc.py", title="Q1 Protein per franc", default=True),
         st.Page("pages/2_Q2_Shop_comparison.py", title="Q2 Shop comparison"),
         st.Page("pages/3_Q3_Protein_per_calorie.py", title="Q3 Protein per calorie"),
         st.Page("pages/4_Q4_Build_your_lunch.py", title="Q4 Build your lunch"),
         st.Page("pages/5_Q5_Plant_vs_animal.py", title="Q5 Plant vs animal"),
         st.Page("pages/6_Q6_Organic_premium.py", title="Q6 Organic premium")]
st.navigation(pages).run()

st.sidebar.caption("Felix & Sadiq · Data Analysis with Python · UZH HS26")
