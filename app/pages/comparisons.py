import streamlit as st  # loading streamlit, for turning python in web app
import pandas as pd  # Loading pandas for handling tables
import matplotlib.pyplot as plt  # Loading matplotlib to draw charts
from matplotlib.patches import Patch  # loading a coloured box for the legend

st.title("Comparisons")  # The title on top of the page
st.header("Q5: Plant vs. animal protein")  # A smaller heading for Q5 section

df = pd.read_csv("data/processed/products_clean.csv")  # load the clean data
df = df[df["category"].isin(["tierisch", "pflanzlich"])]  # only animal and plant protein
df = df[df["promo"] == False]    # normal prices only, no promotions
df = df[df["joke"] == False]     # Removing the dog food row
df = df.dropna(subset=["chf_per_100g_protein"])  # dropping observations with this column empty, without a price per protein it would be too hard to compare
df["group"] = df["category"].map({"tierisch": "animal", "pflanzlich": "plant"}) # creates a new column that translates german to english 

names = {"thunfisch": "Tuna", "huelsenfruechte": "Lentils & beans", "eier": "Eggs",
         "haehnchenbrust": "Chicken breast", "poulet_aufschnitt": "Chicken cold cuts",
         "trutenbrust": "Turkey breast", "tofu": "Tofu", "rinderhack": "Minced beef",
         "fleischersatz": "Meat substitutes", "milchalternative": "Dairy alternatives",
         "schinken": "Ham", "lachs": "Salmon"} # this variable is a dictionary for translating the german names into english
df["product_en"] = df["product_type"].map(names) # this variable translates each row
table = df.groupby(["group", "product_en"])["chf_per_100g_protein"].median().reset_index().sort_values("chf_per_100g_protein") # here i turn the grouped results back into a table we can plot

medians = df.groupby("group")["chf_per_100g_protein"].median() # calculating median price per groups animal and plant
plant = df[df["group"] == "plant"] # keeps only plant rows in a new table
plant_no_legumes = plant[plant["product_type"] != "huelsenfruechte"]["chf_per_100g_protein"].median() # median of plant products without lentils and beans

col1, col2 = st.columns(2)  # splits the page into 2 boxes side by side
col1.metric("Animal protein, median per 100 g", "CHF " + str(round(medians["animal"], ".2f")))  # show a big number in the animal box
col2.metric("Plant protein, median per 100 g", "CHF " + str(round(medians["plant"], ".2f")))  # shows a big number in the plant box

colors = table["group"].map({"animal": "tab:blue", "plant": "tab:orange"})  # Picks blue for animal and orange for plant 
plt.figure(figsize=(9, 5.5))  # plots an empty chart with fixed size
plt.barh(table["product_en"], table["chf_per_100g_protein"], color=colors)  # adds the horizontal bars
plt.axvline(medians["animal"], color="tab:blue", linestyle="--", label="All animal: " + str(round(medians["animal"], 2))) # adds vertical dashed line at the animal median price
plt.axvline(medians["plant"], color="tab:orange", linestyle="--", label="All plant: " + str(round(medians["plant"], 2))) # adds vertical dashed line at the plant median
plt.axvline(plant_no_legumes, color="tab:orange", linestyle=":", label="Plant without lentils & beans: " + str(round(plant_no_legumes, 2))) # adds vertical dashed line at the plant median without legumes
lines, labels = plt.gca().get_legend_handles_labels() # collects three lines and their labels for the legend
plt.legend(handles=[Patch(color="tab:blue", label="animal"), Patch(color="tab:orange", label="plant")] + lines, loc="upper right") # adds two colour boxes for product categories and three lines for the different median prices
plt.gca().invert_yaxis() # Flips the order with cheapest at the top and most expensive at the bottom
plt.xlabel("CHF per 100 g protein (median)") # label for x-axis
plt.title("Median price per 100 g protein by product type") # chart title
st.pyplot(plt.gcf())  # shows the finished chart in the app



st.header("Q6: How much more does organic cost?")  # The heading for Q6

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