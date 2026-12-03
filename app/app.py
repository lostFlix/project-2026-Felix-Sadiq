# app.py - Protein Lunch Finder, this file only builds the menu in the sidebar
# start from the repo root:  streamlit run app/app.py
# every question has its own page in app/pages/, the website opens on Q1
import streamlit as st

st.set_page_config(page_title="Protein Lunch Finder", layout="wide")

pages = [st.Page("pages/1_Q1_Protein_per_franc.py", title="Q1 Protein per franc", default=True),
         st.Page("pages/2_Q2_Shop_comparison.py", title="Q2 Shop comparison"),
         st.Page("pages/3_Q3_Protein_per_calorie.py", title="Q3 Protein per calorie"),
         st.Page("pages/4_Q4_Build_your_lunch.py", title="Q4 Build your lunch"),
         st.Page("pages/5_Q5_Plant_vs_animal.py", title="Q5 Plant vs animal"),
         st.Page("pages/6_Q6_Organic_premium.py", title="Q6 Organic premium")]
st.navigation(pages).run()   #only these 6 pages show up in the sidebar, no extra "app" page on top
