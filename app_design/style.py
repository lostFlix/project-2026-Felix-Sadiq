# style.py - the look of app_design: apple style css, colors, big headers, number cards and chart settings
# only the look lives here, the analysis on every page is the same as in app/
import html
import altair as alt
import streamlit as st

FONT = "-apple-system, BlinkMacSystemFont, 'SF Pro Display', 'SF Pro Text', 'Helvetica Neue', Helvetica, Arial, sans-serif"

# apple system colors
BLUE, GREEN, ORANGE, PINK = "#0071E3", "#30B158", "#FF9500", "#FF375F"
PURPLE, TEAL, INDIGO, YELLOW = "#AF52DE", "#32ADE6", "#5856D6", "#FFCC00"
INK, GRAY, LIGHT = "#1D1D1F", "#86868B", "#E8E8ED"

# every shop keeps the same color on every page
SHOP_COLORS = {"Aldi": "#0A84FF", "Lidl": "#FF9F0A", "Coop": "#FF375F", "Migros": "#30B158"}


def shop_scale():
    """altair color scale with the shop colors"""
    return alt.Scale(domain=list(SHOP_COLORS), range=list(SHOP_COLORS.values()))


CSS = """
<style>
html, body, .stApp, h1, h2, h3, h4, h5, p, li, label, button, input, textarea,
[data-testid="stMarkdownContainer"], [data-testid="stMetric"], [data-testid="stSidebarNav"] {
    font-family: FONT !important;
    -webkit-font-smoothing: antialiased;
}
.stApp { background: #F5F5F7; }
[data-testid="stHeader"] { background: rgba(245,245,247,0.72); backdrop-filter: saturate(180%) blur(20px); }
.block-container { max-width: 1140px; padding-top: 3.2rem; padding-bottom: 6rem; }

/* big apple headline on top of every page */
.hero { padding: 6px 0 26px; animation: rise .7s cubic-bezier(.2,.8,.2,1) both; }
.eyebrow { font-size: 17px; font-weight: 600; letter-spacing: .01em; margin-bottom: 4px; }
.hero h1.hero-title { font-size: 60px; line-height: 1.04; font-weight: 700; letter-spacing: -0.028em;
    color: #1D1D1F; margin: 0; padding: 0; }
.hero .hero-sub { font-size: 23px; line-height: 1.35; color: #6E6E73; margin: 14px 0 0; max-width: 780px;
    font-weight: 400; letter-spacing: -0.01em; }

/* number cards */
.kpi-grid { display: grid; grid-template-columns: repeat(auto-fit, minmax(210px, 1fr)); gap: 16px; margin: 4px 0 26px; }
.kpi { background: #FFFFFF; border-radius: 22px; padding: 22px 24px 20px;
    box-shadow: 0 1px 2px rgba(0,0,0,.04), 0 10px 30px rgba(0,0,0,.05);
    transition: transform .45s cubic-bezier(.2,.8,.2,1), box-shadow .45s cubic-bezier(.2,.8,.2,1);
    animation: rise .8s cubic-bezier(.2,.8,.2,1) both; }
.kpi:nth-child(2) { animation-delay: .06s; } .kpi:nth-child(3) { animation-delay: .12s; } .kpi:nth-child(4) { animation-delay: .18s; }
.kpi:hover { transform: translateY(-5px) scale(1.015); box-shadow: 0 2px 6px rgba(0,0,0,.05), 0 22px 48px rgba(0,0,0,.11); }
.kpi-label { font-size: 13px; font-weight: 600; color: #6E6E73; letter-spacing: .01em; }
.kpi-value { font-size: 34px; font-weight: 700; letter-spacing: -0.025em; line-height: 1.12; margin-top: 8px; }
.kpi-value.small { font-size: 22px; letter-spacing: -0.015em; line-height: 1.2; }
.kpi-note { font-size: 13px; color: #86868B; margin-top: 6px; line-height: 1.35; }
.dot { display: inline-block; width: 8px; height: 8px; border-radius: 50%; margin-right: 7px; vertical-align: 1px; }

/* white cards (style.card) */
[class*="st-key-card_"] {
    background: #FFFFFF; border: none !important; border-radius: 24px !important;
    box-shadow: 0 1px 2px rgba(0,0,0,.04), 0 10px 30px rgba(0,0,0,.05);
    padding: 26px 28px 18px !important; transition: box-shadow .45s cubic-bezier(.2,.8,.2,1), transform .45s cubic-bezier(.2,.8,.2,1);
    animation: rise .8s cubic-bezier(.2,.8,.2,1) both;
}
[class*="st-key-card_"]:hover { box-shadow: 0 2px 6px rgba(0,0,0,.05), 0 20px 46px rgba(0,0,0,.09); transform: translateY(-2px); }

h2, h3 { color: #1D1D1F !important; font-weight: 650 !important; letter-spacing: -0.018em !important; }
h3 { font-size: 26px !important; }
[data-testid="stCaptionContainer"], .stCaption { color: #86868B !important; }
[data-testid="stMetric"] { background: #F5F5F7; border-radius: 16px; padding: 14px 16px; }
[data-testid="stMetricValue"] { font-weight: 700; letter-spacing: -0.02em; }
[data-testid="stDataFrame"] { border-radius: 14px; overflow: hidden; }
[data-testid="stExpander"] details { border: none; border-radius: 16px; background: #F5F5F7; }

/* sidebar like a frosted glass panel */
[data-testid="stSidebar"] { background: rgba(255,255,255,0.78); backdrop-filter: saturate(180%) blur(24px);
    border-right: 1px solid rgba(0,0,0,.06); }
[data-testid="stSidebarNav"] a { border-radius: 10px; transition: background .25s; }
[data-testid="stSidebarNav"] a:hover { background: rgba(0,113,227,.08); }
[data-testid="stSidebarNav"] a[aria-current="page"] { background: rgba(0,113,227,.12); }
[data-testid="stSidebarNav"] a[aria-current="page"] span { color: #0071E3 !important; font-weight: 600; }

/* tabs as pills */
[role="tablist"] { gap: 6px; border-bottom: none !important; }
[role="tablist"] [role="tab"] { border-radius: 980px !important; padding: 6px 18px !important;
    background: #E8E8ED; border: none !important; transition: background .25s; }
[role="tablist"] [role="tab"]:hover { background: #DCDCE1; }
[role="tablist"] [role="tab"][aria-selected="true"] { background: #1D1D1F; }
[role="tablist"] [role="tab"][aria-selected="true"] p { color: #FFFFFF !important; }
[data-baseweb="tab-highlight"], [data-baseweb="tab-border"] { display: none !important; }

/* blue chips and slider like apple controls */
[data-testid="stMultiSelectTagsContainer"] > span > span { background: #0071E3 !important; border-radius: 980px !important; }
[data-testid="stSlider"] [role="slider"] { background: #FFFFFF !important; box-shadow: 0 1px 4px rgba(0,0,0,.25); }

/* small metric numbers inside the lunch cards should fit and wrap */
[data-testid="stMetricValue"] { font-size: 24px !important; }
[data-testid="stMetricValue"] p, [data-testid="stMetricValue"] > div { white-space: normal !important; overflow: visible !important; text-overflow: clip !important; font-size: 21px !important; line-height: 1.2 !important; }

@keyframes rise { from { opacity: 0; transform: translateY(16px); } to { opacity: 1; transform: none; } }
</style>
""".replace("FONT", FONT)


def card(name):
    """white card with round corners (the key gives it a css class)"""
    return st.container(border=True, key="card_" + name)


def apply_css():
    st.html(CSS)


def hero(number, title, subtitle, color):
    """big headline: small colored 'Question x', the title and one line below"""
    st.html(f'<div class="hero"><div class="eyebrow" style="color:{color}">Question {number}</div>'
            f'<h1 class="hero-title">{html.escape(title)}</h1>'
            f'<p class="hero-sub">{html.escape(subtitle)}</p></div>')


def kpis(cards):
    """row of white number cards. cards = list of (label, value, note, color)"""
    parts = []
    for label, value, note, color in cards:
        size = " small" if len(str(value)) > 16 else ""
        parts.append(f'<div class="kpi"><div class="kpi-label"><span class="dot" style="background:{color}"></span>'
                     f'{html.escape(str(label))}</div>'
                     f'<div class="kpi-value{size}" style="color:{color}">{html.escape(str(value))}</div>'
                     f'<div class="kpi-note">{html.escape(str(note))}</div></div>')
    st.html('<div class="kpi-grid">' + "".join(parts) + '</div>')


def show(chart, height=360):
    """same calm chart look everywhere, then show it"""
    chart = (chart.properties(height=height, background="transparent")
             .configure(font=FONT)
             .configure_view(stroke=None)
             .configure_axis(labelColor=GRAY, titleColor=GRAY, labelFontSize=12, titleFontSize=12,
                             titleFontWeight=500, gridColor="#EEEEF0", domain=False, tickColor="#E5E5EA",
                             labelPadding=6, titlePadding=10)
             .configure_legend(labelColor=INK, labelFontSize=13, titleColor=GRAY, titleFontSize=12,
                               titleFontWeight=500, symbolType="circle", symbolSize=110, padding=6)
             .configure_title(color=INK, fontSize=15, fontWeight=600, anchor="start"))
    st.altair_chart(chart, width="stretch", theme=None)


def hover(field):
    """highlight the thing under the mouse, the rest gets lighter"""
    return alt.selection_point(on="pointerover", clear="pointerout", fields=[field])


def zoom():
    """zoom with shift + scroll and move by dragging, normal scrolling still moves the page"""
    return alt.selection_interval(bind="scales", zoom="wheel![event.shiftKey]")
