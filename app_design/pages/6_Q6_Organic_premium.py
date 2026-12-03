import streamlit as st  # loading streamlit, for turning python in web app
import pandas as pd  # Loading pandas for handling tables
import matplotlib.pyplot as plt  # Loading matplotlib to draw charts

st.title("Q6: How much more does organic cost?")  # The title on top of the page

df = pd.read_csv("data/processed/products_clean.csv") # Reading the clean data into the table
df = df[df["category"].isin(["milch", "tierisch", "pflanzlich", "high_protein"])] #Only keeps protein categoires dairy, animal, plant and high-protein
df = df[df["promo"] == False] #normal prices only, no promotions
df = df[df["joke"] == False] #removes dog food row
df = df.dropna(subset=["price_per_kg"]) #removes rows without price per kilogram
df["bio"] = df["product"].str.contains(r"\bbio\b|alnatura|naturaplan|taifun|demeter", case=False) # New column "bio" that checks and returns the value true if a name contains bio or is from an organic brand

counts = df.groupby(["product_type", "bio"]).size().unstack(fill_value=0) # counts number of organic products per product type
types = counts[(counts[True] >= 10) & (counts[False] >= 10)].index # Only picks the ones with at least 10 organic and 10 normal products
compare = df[df["product_type"].isin(types)] # table with only the picked products

premium = compare.groupby(["product_type", "bio"])["price_per_kg"].median().unstack()  # median price per kg, normal and organic side by side
premium.columns = ["normal", "organic"]  # readable column names instead of False/True
premium["premium_pct"] = ((premium["organic"] / premium["normal"] - 1) * 100).round(0)  # how many % more organic costs
names = {"eier": "Eggs", "huelsenfruechte": "Lentils & beans", "joghurt": "Yogurt", "rinderhack": "Minced beef", "tofu": "Tofu"}  # German to English
premium.index = premium.index.map(names)  # translate the product types
premium = premium.sort_values("premium_pct").round(2)  # sort from smallest to largest premium

chart = premium[["normal", "organic"]].copy()  # only the two price columns for the chart
chart.index = premium.index + " (+" + premium["premium_pct"].astype(int).astype(str) + "%)"  # adding the premium to the name
ax = chart.plot.barh(figsize=(8, 4.5), color=["tab:gray", "tab:green"])  # draw the chart and save it as ax
for bars in ax.containers:  # for the gray and the green bars
    ax.bar_label(bars, fmt="%.2f", padding=3)  # adding price next to each bar, with 2 decimals
plt.xlim(0, 26)  # making the x-axis a bit longer so the numbers fit
plt.xlabel("Median price in CHF per kg")  # label for the x-axis
plt.ylabel("")  # no label on the y-axis, the names are enough
plt.title("Normal vs. organic price by product type")  # adding title
st.pyplot(ax.figure)  # shows the chart in the streamlit app
st.caption("Only product types with at least 10 organic and 10 normal products are compared.")  # adding a small note under the chart
