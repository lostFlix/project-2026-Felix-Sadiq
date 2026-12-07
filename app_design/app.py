# app_design/app.py - the nicer looking copy of our website (the old one is still in app/)
# start from the repo root:  streamlit run app_design/app.py
# this file builds the menu and sets the look (font, colours, boxes) for all pages
import matplotlib.pyplot as plt
import streamlit as st

st.set_page_config(page_title="Protein Lunch Finder", layout="wide")

#css = small style rules for the website: arial everywhere, white boxes with a soft border, calm gray colours
st.html("""
<style>
html, body, h1, h2, h3, h4, p, li, label, button, input, textarea,
[data-testid="stMarkdownContainer"], [data-testid="stMetric"], [data-testid="stSidebarNav"] {
    font-family: Arial, Helvetica, sans-serif !important;
}
.block-container { max-width: 1100px; padding-top: 2.5rem; }
h1 { font-size: 2rem !important; font-weight: 700 !important; color: #222; }
h2, h3 { font-size: 1.25rem !important; font-weight: 600 !important; color: #333; }
[data-testid="stCaptionContainer"] { color: #777; }
[data-testid="stVerticalBlockBorderWrapper"] { background: white; border-radius: 10px; }
[data-testid="stMetric"] { background: #f4f4f4; border-radius: 8px; padding: 14px 16px; }
[data-testid="stMetricValue"] { font-size: 1.6rem; }
[data-testid="stSidebar"] { border-right: 1px solid #e2e2e2; }
button { transition: transform 150ms ease-out; }
button:active { transform: scale(0.97); }
</style>
""")

#same calm look for all matplotlib charts
plt.rcParams["font.family"] = "sans-serif"
plt.rcParams["font.sans-serif"] = ["Arial", "Liberation Sans", "DejaVu Sans"]  #arial, or the closest font if a computer doesn't have it
plt.rcParams["axes.spines.top"] = False     #no box around the chart, only the 2 axes
plt.rcParams["axes.spines.right"] = False
plt.rcParams["axes.edgecolor"] = "#999999"
plt.rcParams["axes.titleweight"] = "bold"
plt.rcParams["axes.titlelocation"] = "left"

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
