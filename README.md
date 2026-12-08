## Protein Lunch Finder

Data Analysis with Python (Felix & Sadiq)
**Team:** Felix Maximilian Bauer, Sadiq 
**GitHub:** https://github.com/lostFlix/project-2026-Felix-Sadiq
**Presentation:** [reports/presentation.pdf](reports/presentation.pdf)

Main question: Where in Zurich do I get the cheapest protein for my lunchbreak at uni?
And how do supermarkets differ in prices of certain products? We compare Aldi, Lidl, Coop and Migros

## 3 Takeaways
- Shopping “the same products” at a discounter does save a significant amount of money:
  In numbers; Aldi 110.95 vs. Coop 181.52 CHF for the same basket --> coop is 64% more expensive than Aldi.
- I got kind of surprised when I saw that lentils are the cheapest protein source in this analysis
- I realized how dramatic “missing data” affects the analysis especially if you want to compare products (here nutrition scales) so data collecting and cleaning is the most important part.

## Ai-Disclaimer
- Q1-3 I did by myself I surely asked AI for some help and how to solve the questions in code language.
- Q4 partly AI partly human. Like the label ideas and the starting code does come from me but to mostly bread and veggies, I asked AI to copy my code for Toppings.
  The idea and the way I decided to label the products using general categories and dummy variables came from me. I also selected which products to take from the dataset myself and then told AI to search for the following keywords in the dataset and check whether it worked and whether everything was available.
- Q5–6 was done by Sadiq.
- Website V1 was my attempt to build a website after coding and learning through coding with AI. So it was partly AI-assisted, but I did a big part of the actual coding myself.
- The other version was fully AI-generated, also to show you something visually appealing and easy to understand.
- Data collection was fully AI-driven. However, I had to constantly supervise the agent because of errors.
- Data cleaning was partly done by me and partly by AI. While coding with the dataset, errors kept occurring, especially when categorizing the products.
- I used AI to translate my text but put a lot of effort into writing and correcting texts to make sure you guys don't feel like I just asked AI to answer the questions.

## How we got the Data
- `data/raw/products_raw.csv` --> all data from Aldi, Lidl, Migros and Coop
- `data/raw/product_pages_nutrition.csv`--> exact nutrition values from single product pages (Migros + Coop)-> at Aldi and Lidl we couldn't find reliable data
- `data/raw/first_dataset_56.csv`--> a fun dataset for a bad joke
- `data/processed/products_clean.csv`--> clean dataset, 1682 products

Prices of the products were collected on 25 November 2026
!!!Lidl and Aldi don't show nutrition values online so for them (for products without a product page) we use reference values per product type from the Swiss food composition database which we added a column `nutrition_source` to show the source of our data...
As I already said in the presentation, I had such a big vision in terms of a Lunch-Planner-App in the beginning but after I spend like 2 Days of Agentic Data collection, I realized, that it's almost impossible to turn my "Vision" into this app, not with this Data and my understanding of Programming...

For example; 
the nutrition I collected from the Swiss food composition database, they are just predictions and not pretty accurate for every product.
And because I'm really into "Bodybuilding", a difference of 50kcal more or less does matter in my understanding...
So I got really upset because it didn't turn out as accurate as I expected...
But I think for people who doesn't weigh their olive oil and salt each day before, this app-Idea helps to get some suggestions in terms of Proteinfoodstuff.
I did use AI for Data collecting and even to push my commits, (it even put itself into the commits as an author...)
I think most of the part I used it to check my code and my way of thinking.. and if the code catches my way of thinking
However I did a lot of cleaning and checking by myself because as seem AI DOES ERRORS and in terms of working in the way I wanted it to do, it quite didn't catch my kind of thinking.
And I ended up using the vocal function (10 minutes of me talking) and gave him my kind of Horizon...
It teached me how to prepare for the Vocabulary-Test and stuff and it did (hopefully) a great work.
But I agree Justinas 100%, sometimes it's helpful but sometimes it's just better to do it by yourself in order to understand what it is doing...
I hope you get what I mean..
Really often it did help me in terms of Programming, because I'm really new into Programming and I'm still really overwhelmed working with VS Code, GitHub, pushing things on terminal, getting to my dictionary and switching folders 
This is also one of my recommendations for the next course, to help beginners even more to work with all of this apps...
Maybe even more explaining small things in person to get like instant feedback, what worked and what students just don't get...


Anyways so I think I spend the most of the time planning to put my vision in terms of what I want to do AI in terms of coding and filtering into commands and code which I also get.
Also a lot of Error controlling and understanding the code.
I usually started coding and then ask Claude for errors, but for example I asked it to help me first understanding the code and then to explain it..
My English and following grammar sometimes are painful to read so I also used it for translation but I hope you still got my "taste" and my way of handling this Seminar...
(and yes am reading what it corrected and adjust it)

To build the clean file again:

```
python src/build_products.py
```

## Plan 

- **Q1 protein price:** which shop and product gives protein the cheapest? 
-> `chf_per_100g_protein` (I will add more categories to reduce error potential)
just a simple column order/ sorting to have like a nice overview and I thinks it's interesting for people who want to start this sport/protein-intake counting.
Because the top 10 were all the same, I added some columns to show the product with the highest protein per franc for each category: for example : Milk products, meat...
Actually the first output impressed me because I do this protein intake counting quite a while and I had in mind: chicken tuna or Magerquark, would do win.
- Overall winner: Coop Natura red lentils, **1.38 CHF per 100 g protein** (dry, needs cooking)
- Ready to eat rawdog winner: Lidl Magerquark, **2.35 CHF per 100 g protein** (1.29 CHF for 500 g)
- Close behind: Migros M-Budget Tofu **2.39**, Migros Thon Wasser **3.33**

- **Q2 shop ranking:** same product type in all 4 shops, compared by `price_per_kg`
to see if there is a big gap between shopping "staple food" at discounters and premium-shops, 
So I intended not to take fancy high protein products and stuck to the basics...
As I also wrote in the codes; I know there is gonna be for sure a kind of bias because of the data and especially because the data for the discounters is pretty sloppy but you can see a tendency which is quite nice to see...
I double checked it with Rankings online and my data analysis came to the same result as:
Aldi is the cheapest but if u use Promo codes and personal vouchers, Lidl slightly wins.
(1 kg of each of the 10 products all four shops have)
- **Aldi 110.95, Lidl 125.47, Migros 171.18, Coop 181.52 CHF**
- Aldi is the cheapest shop in 7 of 12 products
- With sale prices included, Lidl is slightly ahead: **122.28** vs Aldi **122.70**

- **Q3 protein share of calories:** `protein_100g * 4 / kcal_100g` this isn't unique, so everyone or every fitness app or AI can answer this question but for me it's a gimmick which fits into this app and it's easy to do and again could be quite entertaining for "beginners"
- No. 1: Migros Thon Wasser, **96 %** of the kcal come from protein. 
The top 10 are only chicken, turkey and tuna representing the boring diet of bodybuilders (if they cut weight for competition)
- Best vegetarian: Migros You Skyr Nature, **79 %**
- Best vegan: Planted Nature geschnetzelt, **67 %**. The first legume is only on place **41 of 109** vegan products

- **Q4 hidden cheap gymbro foods:** ranking of the cheapest and leanest protein products in terms of kcal
same as said in Q3 and I wanted to do this for myself because as you may noticed, I'm really into the food-tracking and protein/gym-bubble and it did make fun to look at the results...
This Task took the most of effort because it's really hard to build this kind of choosing path and no lying I had a lot of talking with Claude to set up this filtering process in order to satisfy my Vision, I had at the beginning of the coding.
And I quite easily touched the borders of my thought process and putting this into code.
because I wanted the code to give me food to eat right away without any kitchen and special utensils, which is also kinda healthy and which is cheap.
But first filter food to eat by hand and filter food which is cheap per portion and isn't a huge family sized pack took a lot modelling and also a lot of stepping back from my vision and accept some borders in order to not vibe code totally...
So I used a lot of labelling and dummy-variables to make it kinda work and it got rather a Sandwich planner than a nice lunch planner but it also showed me:
If I want to have certain criterias there isn't a lot of variety in terms of food...
Which also reflects the boring way of eating like a bodybuilder...
I wanted to include a tracker of salt per lunch-serving but this would have killed the system because cheap protein often correlates with a high salt percentage...
I still had a lot of fun doing it and I definitely learned a lot in this course 
one is definitely (a German quote: man kann keine eierlegende Wollmilchsau haben, which basically says, you can't have the one in all solution for all of your problems, even though you have access to AI)
And understanding coding is really frustrating and take a lot of patience...

- **57 lunch ideas**: Aldi 7, Lidl 11, Coop 18, Migros 21. 46 of them are low fat (≤ 20 % of kcal from fat), 8 are vegan
- Till price: **2.85 to 12.45 CHF**, median 6.48. Protein: **27 to 80 g**, median 49 g
- Cheapest idea per shop:
  - Lidl **2.85 CHF / 48 g** (wheat toast + tuna + tomato)
  - Aldi **2.91 / 36 g**
  - Migros **3.30 / 34 g**
  - Coop **3.32 / 30 g**
- Median CHF per 30 g protein: **Aldi 3.37, Lidl 3.46, Migros 4.07, Coop 4.87**

**The Known gaps**
- Every Aldi idea contains at least one estimated price (Aldi fruit and vegetable prices were copied from Lidl)
- Fruit and vegetable nutrition values are all AI estimates but that's not that deep
- Share of ideas where bread, topping or side is not from the exact product page: Aldi, Coop and Lidl 100 %, Migros 90 %
- **31 of 57** ideas are "dominated": in the same shop there is a cheaper idea with more protein
- **41 of 57** ideas leave part of the bread pack over (you buy a whole pack for one lunch)
- The (I called it) greedy selection depends on the sort order
- IF YOU WANNA STICK TO YOUR DIET AND SAVE MONEY THERE IS NOT THAT MUCH SPACE FOR THE TASTE 

- **Q5 plant protein vs. animal protein in terms of price**
easy comparison
- Plant **9.90**, animal **11.42**
- Plant without legumes **12.06**
- Plant protein is only cheaper because of legumes, which make up **77 of 149** plant products

- **Q6 organic vs non organic pricing on the "same" product** 
- Tofu **+2 %**
- Minced beef **+7 %**
- Yogurt **+14 %**
- Lentils & beans **+28 %**
- Eggs **+60 %**
- Chicken, salmon and cheese were not compared (too few organic products)

Q5 and Q6 I created and gave Sadiq these questions to answer but I thought: it won't hurt to give you my kind of interpretation about the results



**Sources**
- Shop websites: aldi-suisse.ch, lidl.ch, coop.ch, migros.ch (prices from 25 Nov 2026)
- Swiss Food Composition Database (BLV): https://naehrwertdaten.ch (reference values for Aldi/Lidl)
- Open Food Facts: https://ch-en.openfoodfacts.org (9 Aldi/Lidl products matched by hand)

**How we collected it**
- Simple scraping with Python (curl) did not work: the shops answer with HTTP 403 (bot protection)
- So an AI agent searched the normal shop websites in the browser, page by page
- 41 search terms x 4 shops, plus nutrition from 757 single Migros/Coop product pages



## Cleaning
- `src/build_products.py`: raw -> clean, 3508 -> 1682 rows, can be run again and gives the same file
- `product_type` comes from keywords in the product name -> keywords also hit wrong products
- We checked top/bottom 10 of every ranking by hand and found e.g.:
  - Aldi cat treats (DREAMIES) typed as salmon
  - Migros cat soup (Sheba) typed as tuna
  - Aldi coffee beans typed as beans (legumes)
  - 9 plant yogurts typed as dairy -> fixed to vegan
- Filters for all questions: only protein categories, no dog food row (`joke`), normal prices only (`promo`), no missing protein/price
- Full list: [reports/data_issues.md](reports/data_issues.md)
- Plan with all questions and methods: [reports/analysis_plan.md](reports/analysis_plan.md)


## Analysis
Every question has its own notebook with table + bar chart:
- Q1 [notebooks/q1_protein_price.ipynb](notebooks/q1_protein_price.ipynb)
- Q2 [notebooks/q2_basket.ipynb](notebooks/q2_basket.ipynb)
- Q3 [notebooks/q3_protein_per_kcal.ipynb](notebooks/q3_protein_per_kcal.ipynb)
- Q4 [notebooks/q4_build_lunch.ipynb](notebooks/q4_build_lunch.ipynb)
- Q5 [notebooks/q5_plant_vs_animal.ipynb](notebooks/q5_plant_vs_animal.ipynb)
- Q6 [notebooks/q6_organic_premium.ipynb](notebooks/q6_organic_premium.ipynb)


**Bonus:** our own scraped dataset from 4 shop websites + interactive Streamlit app with one page per question
## Who did what
- Felix: data collection + cleaning, Q1, Q2, Q3, Q4, Streamlit app (Q1–Q4 pages)
- Sadiq: Q5, Q6 (notebooks + app pages), requirements.txt for Streamlit Cloud, updates to the analysis plan





## Feedback
I really enjoyed the way you guys made this seminar, it was funny and I learned a lot easily which I think is the most important part.
having this nice easy atmosphere you guys brought to the classroom was really nice and I enjoyed it really.
So my personal Feedback in terms of improving would be:
For me coming as an absolute newbie in terms of programming I had a real hard time to navigate between all those tools: VS Code, GitHub, Jupyter Notebook, pandas and so on...
so I started asking AI for some help and ended asking Claude to push my commits on GitHub which it directly used to implement itself into the Authors xD (I still love you Claude)
I think learning the basics the hard way helped me so stick to the hand written test!
I would have wished to have the seminar going a bit longer or having more presence hours to ensure nobody stays left behind.
because if you stay behind it's really hard to catch up especially if you have other courses and this course having "only" 3 ECTS, so maybe a longer seminar followed by more Credits?
But remember I'm a Exchange and I'm not familiar with this uni and system so on...
Still: the TA was really helping and did a great job so as The Prof
I learned more than in other courses


## App

streamlit run app/app.py          # our version I DECIDED PURPOSELY TO STICK TO BASIC WEBSITE DESIGN BECAUSE IN THE AGE OF AI, I CAN EASILY ASK IT TO MAKE MY APP FANCY BUT USING THIS OLD "UGLY" LAYOUT FOLLOWS MORE MY CHARM OF PROGRAMMING (AT LEAST HONEST)


streamlit run app_design/app.py   # AI design copy

Q4 data is built with:

python3 src/build_lunch.py
python3 src/combine_lunch.py
python3 src/check_lunch.py
