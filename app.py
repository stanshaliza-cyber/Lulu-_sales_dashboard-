import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
from scipy.stats import norm

st.set_page_config(
    page_title="LuLu Hypermart DSO — Analytics",
    page_icon="🛒",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ── Brand colours ──────────────────────────────────────────────────────────────
LULU_RED   = "#CC0000"
LULU_DARK  = "#990000"
SEG_COLORS = {
    "Budget":    "#B5D4F4",
    "Regular":   "#378ADD",
    "Premium":   "#AFA9EC",
    "Wholesale": "#EF9F27",
    "Corporate": "#D85A30",
}
TIER_COLORS = {
    "Blue":     "#378ADD",
    "Silver":   "#888780",
    "Gold":     "#EF9F27",
    "Platinum": "#7F77DD",
}
PAY_COLORS = ["#378ADD","#7F77DD","#888780","#1D9E75","#EF9F27","#D4537E"]

# ── Custom CSS ─────────────────────────────────────────────────────────────────
st.markdown(f"""
<style>
    [data-testid="stAppViewContainer"] {{ background: #FAFAFA; }}
    [data-testid="stSidebar"] {{ background: #1a1a1a; }}
    [data-testid="stSidebar"] * {{ color: #e0e0e0 !important; }}
    [data-testid="stSidebar"] .stSelectbox label,
    [data-testid="stSidebar"] .stMultiSelect label {{ color: #aaa !important; font-size:13px; }}
    .metric-card {{
        background: white;
        border-radius: 10px;
        padding: 18px 20px;
        border-left: 4px solid {LULU_RED};
        box-shadow: 0 1px 4px rgba(0,0,0,0.07);
    }}
    .metric-label {{ font-size: 12px; color: #888; margin-bottom: 4px; text-transform: uppercase; letter-spacing: .5px; }}
    .metric-value {{ font-size: 26px; font-weight: 600; color: #1a1a1a; }}
    .metric-sub   {{ font-size: 12px; color: #aaa; margin-top: 2px; }}
    .section-header {{
        font-size: 15px; font-weight: 600; color: #1a1a1a;
        border-bottom: 2px solid {LULU_RED};
        padding-bottom: 6px; margin-bottom: 16px;
    }}
    .top-bar {{
        background: {LULU_RED};
        padding: 14px 24px;
        border-radius: 10px;
        margin-bottom: 20px;
        display: flex;
        align-items: center;
        justify-content: space-between;
    }}
    .top-bar h1 {{ color: white; font-size: 20px; margin: 0; }}
    .top-bar p  {{ color: rgba(255,255,255,.75); font-size: 13px; margin: 0; }}
    div[data-testid="stPlotlyChart"] {{ border-radius: 10px; }}
    .stDataFrame {{ border-radius: 10px; overflow: hidden; }}
</style>
""", unsafe_allow_html=True)

# ── Data generation ────────────────────────────────────────────────────────────
@st.cache_data
def generate_data():
    np.random.seed(42)
    import random
    random.seed(42)
    from datetime import datetime, timedelta

    N = 1000
    first_names = ["Mohammed","Ahmed","Fatima","Aisha","Omar","Ali","Sara","Layla","Hassan","Nour",
                   "Raj","Priya","Ankit","Deepa","Sanjay","Ravi","Meera","Vikram","Kavya","Arjun",
                   "James","Emma","Daniel","Sophie","Michael","Laura","David","Anna","Chris","Kate",
                   "Yusuf","Khadija","Ibrahim","Mariam","Khalid","Zainab","Tariq","Hana","Saeed","Rima",
                   "Liu","Wei","Jing","Fang","Chen","Min","Xiao","Ying","Hao","Lan"]
    last_names  = ["Al Rashid","Al Maktoum","Al Mansoori","Al Hashimi","Al Zaabi",
                   "Sharma","Patel","Singh","Kumar","Gupta","Nair","Mehta",
                   "Smith","Johnson","Williams","Brown","Jones","Taylor",
                   "Hassan","Ali","Khan","Sheikh","Malik","Siddiqui",
                   "Wang","Li","Zhang","Chen","Liu","Yang"]

    nationalities = ["Emirati","Indian","Pakistani","Filipino","Egyptian","British",
                     "American","Chinese","Bangladeshi","Sri Lankan","Jordanian","Lebanese"]
    nat_w = [.12,.28,.12,.10,.08,.05,.04,.05,.06,.04,.03,.03]

    segments   = ["Premium","Regular","Budget","Wholesale","Corporate"]
    seg_w      = [.15,.40,.25,.12,.08]

    cust_types = ["Individual","Family","Business","Tourist","Expat"]
    type_w     = [.25,.35,.10,.05,.25]

    product_cats = ["Fresh Produce","Bakery","Dairy & Eggs","Meat & Seafood",
                    "Beverages","Snacks & Confectionery","Household Essentials",
                    "Personal Care","Electronics","Clothing & Apparel","Baby & Kids","Health & Wellness"]

    payment_methods = ["Credit Card","Debit Card","Cash","Apple Pay","LuLu Points Redemption","Bank Transfer"]
    pay_w           = [.30,.25,.20,.12,.08,.05]

    store_zones = ["Zone A – Fresh Market","Zone B – Grocery","Zone C – Electronics",
                   "Zone D – Fashion","Zone E – Food Court","Self-Checkout","Online Pickup"]

    loyalty_tiers = ["Blue","Silver","Gold","Platinum"]
    loyalty_w     = [.45,.30,.17,.08]

    segment   = np.random.choice(segments, N, p=seg_w)
    base_spend = {"Premium":800,"Regular":280,"Budget":120,"Wholesale":1500,"Corporate":2000}
    spend_sd   = {"Premium":300,"Regular":100,"Budget":50,"Wholesale":600,"Corporate":800}
    basket     = np.array([max(30, np.random.normal(base_spend[s], spend_sd[s])) for s in segment]).round(2)

    vfreq_map  = {"Premium":(6,3),"Regular":(4,2),"Budget":(2,1),"Wholesale":(2,1),"Corporate":(1,1)}
    visit_freq = np.array([max(1,int(np.random.normal(*vfreq_map[s]))) for s in segment])

    loyalty    = np.random.choice(loyalty_tiers, N, p=loyalty_w)
    pts_map    = {"Blue":(200,100),"Silver":(800,300),"Gold":(2500,700),"Platinum":(6000,1500)}
    pts        = np.array([max(0,int(np.random.normal(*pts_map[t]))) for t in loyalty])

    disc_map   = {"Premium":.10,"Regular":.05,"Budget":.02,"Wholesale":.08,"Corporate":.12}
    discount   = np.array([round(random.uniform(0,disc_map[s]),2) for s in segment])
    net_spend  = (basket*(1-discount)).round(2)

    nps_base   = {"Premium":8,"Regular":7,"Budget":6,"Wholesale":7,"Corporate":8}
    nps        = np.array([min(10,max(1,int(np.random.normal(nps_base[s],1.5)))) for s in segment])

    churn_map  = {"Platinum":.05,"Gold":.10,"Silver":.20,"Blue":.35}
    churn      = np.array(["High" if random.random()<churn_map[t]*1.5
                           else "Medium" if random.random()<churn_map[t]*3
                           else "Low" for t in loyalty])

    base_date  = datetime(2024,5,1)
    dates      = [(base_date+timedelta(days=int(d))).strftime("%Y-%m-%d")
                  for d in np.random.randint(0,365,N)]

    df = pd.DataFrame({
        "Customer ID":       [f"LLU-DSO-{str(i).zfill(5)}" for i in range(1,N+1)],
        "Full Name":         [f"{random.choice(first_names)} {random.choice(last_names)}" for _ in range(N)],
        "Nationality":       np.random.choice(nationalities, N, p=nat_w),
        "Age":               np.clip(np.random.normal(35,10,N).astype(int),18,72),
        "Customer Segment":  segment,
        "Customer Type":     np.random.choice(cust_types, N, p=type_w),
        "Product Category":  np.random.choice(product_cats, N),
        "Basket Size (AED)": basket,
        "Net Spend (AED)":   net_spend,
        "Discount Applied":  discount,
        "Payment Method":    np.random.choice(payment_methods, N, p=pay_w),
        "Transaction Date":  pd.to_datetime(dates),
        "Store Zone":        np.random.choice(store_zones, N),
        "Loyalty Tier":      loyalty,
        "Loyalty Points":    pts,
        "Visit Freq/Month":  visit_freq,
        "NPS Score":         nps,
        "Churn Risk":        churn,
    })
    return df

df_full = generate_data()

# ── Sidebar filters ────────────────────────────────────────────────────────────
with st.sidebar:
    st.markdown("## 🛒 LuLu DSO Filters")
    st.markdown("---")

    seg_opts = st.multiselect("Customer Segment",
                              df_full["Customer Segment"].unique().tolist(),
                              default=df_full["Customer Segment"].unique().tolist())
    tier_opts = st.multiselect("Loyalty Tier",
                               ["Blue","Silver","Gold","Platinum"],
                               default=["Blue","Silver","Gold","Platinum"])
    nat_opts  = st.multiselect("Nationality",
                               sorted(df_full["Nationality"].unique().tolist()),
                               default=df_full["Nationality"].unique().tolist())
    churn_opt = st.multiselect("Churn Risk",
                               ["Low","Medium","High"],
                               default=["Low","Medium","High"])
    spend_rng = st.slider("Basket Size (AED)", 0, 4500,
                          (0, 4500), step=50)
    st.markdown("---")
    st.caption("LuLu Hypermart — Dubai Silicon Oasis\nSynthetic dataset · 1,000 records")

df = df_full[
    df_full["Customer Segment"].isin(seg_opts) &
    df_full["Loyalty Tier"].isin(tier_opts) &
    df_full["Nationality"].isin(nat_opts) &
    df_full["Churn Risk"].isin(churn_opt) &
    df_full["Basket Size (AED)"].between(spend_rng[0], spend_rng[1])
]

# ── Top bar ────────────────────────────────────────────────────────────────────
st.markdown(f"""
<div class="top-bar">
  <div>
    <h1>🛒 LuLu Hypermart DSO — Customer Analytics</h1>
    <p>Dubai Silicon Oasis · Synthetic Dataset · {len(df):,} records shown</p>
  </div>
  <div style="text-align:right">
    <p style="color:rgba(255,255,255,.9);font-size:15px;font-weight:600;">May 2024 – May 2025</p>
    <p>All figures in AED</p>
  </div>
</div>
""", unsafe_allow_html=True)

# ── KPI row ────────────────────────────────────────────────────────────────────
k1,k2,k3,k4,k5 = st.columns(5)
avg_basket  = df["Basket Size (AED)"].mean()
total_spend = df["Net Spend (AED)"].sum()
avg_nps     = df["NPS Score"].mean()
high_churn  = (df["Churn Risk"]=="High").sum()
high_pct    = high_churn/len(df)*100 if len(df) else 0
avg_pts     = df["Loyalty Points"].mean()

def kpi(col, label, value, sub=""):
    col.markdown(f"""
    <div class="metric-card">
      <div class="metric-label">{label}</div>
      <div class="metric-value">{value}</div>
      <div class="metric-sub">{sub}</div>
    </div>""", unsafe_allow_html=True)

kpi(k1, "Customers", f"{len(df):,}", f"{len(df_full):,} total")
kpi(k2, "Avg Basket", f"AED {avg_basket:,.0f}", f"± AED {df['Basket Size (AED)'].std():,.0f} std dev")
kpi(k3, "Total Net Spend", f"AED {total_spend/1000:,.0f}K", "after discounts")
kpi(k4, "Avg NPS Score", f"{avg_nps:.1f} / 10", "customer satisfaction")
kpi(k5, "High Churn Risk", f"{high_churn:,} ({high_pct:.1f}%)", "need intervention")

st.markdown("<br>", unsafe_allow_html=True)

# ── Row 1: Segment bar + Bell curve ───────────────────────────────────────────
c1, c2 = st.columns([1, 1.4])

with c1:
    st.markdown('<div class="section-header">Average basket by segment</div>', unsafe_allow_html=True)
    seg_agg = df.groupby("Customer Segment")["Basket Size (AED)"].mean().reset_index()
    seg_agg.columns = ["Segment","Avg Basket"]
    seg_agg["Color"] = seg_agg["Segment"].map(SEG_COLORS)
    seg_agg = seg_agg.sort_values("Avg Basket")
    fig_seg = px.bar(seg_agg, x="Avg Basket", y="Segment", orientation="h",
                     color="Segment", color_discrete_map=SEG_COLORS,
                     text=seg_agg["Avg Basket"].map(lambda v: f"AED {v:,.0f}"))
    fig_seg.update_traces(textposition="outside", textfont_size=11)
    fig_seg.update_layout(showlegend=False, margin=dict(l=0,r=40,t=10,b=0),
                          height=280, plot_bgcolor="white", paper_bgcolor="white",
                          xaxis_title="", yaxis_title="",
                          xaxis=dict(showgrid=True, gridcolor="#f0f0f0"))
    st.plotly_chart(fig_seg, use_container_width=True)

with c2:
    st.markdown('<div class="section-header">Basket size distribution (bell curves)</div>', unsafe_allow_html=True)
    x = np.linspace(0, 4200, 400)
    fig_bell = go.Figure()
    for seg in ["Budget","Regular","Premium","Wholesale","Corporate"]:
        sub = df[df["Customer Segment"]==seg]["Basket Size (AED)"]
        if len(sub) < 5:
            continue
        mu, sd, n = sub.mean(), sub.std(), len(sub)
        scale = n * (4200/40)
        y = norm.pdf(x, mu, sd) * scale
        fig_bell.add_trace(go.Scatter(
            x=x, y=y, name=seg, mode="lines", fill="tozeroy",
            line=dict(color=SEG_COLORS[seg], width=2),
            fillcolor=SEG_COLORS[seg]+"44",
        ))
    fig_bell.update_layout(
        margin=dict(l=0,r=0,t=10,b=0), height=280,
        plot_bgcolor="white", paper_bgcolor="white",
        legend=dict(orientation="h", y=-0.18, font_size=11),
        xaxis=dict(title="Basket size (AED)", tickformat=",", gridcolor="#f0f0f0"),
        yaxis=dict(title="Est. count", gridcolor="#f0f0f0"),
    )
    st.plotly_chart(fig_bell, use_container_width=True)

# ── Row 2: Loyalty donut + Payment donut + Nationality bar ────────────────────
c3, c4, c5 = st.columns(3)

with c3:
    st.markdown('<div class="section-header">Loyalty tier split</div>', unsafe_allow_html=True)
    tier_cnt = df["Loyalty Tier"].value_counts().reset_index()
    tier_cnt.columns = ["Tier","Count"]
    fig_tier = px.pie(tier_cnt, names="Tier", values="Count",
                      color="Tier", color_discrete_map=TIER_COLORS,
                      hole=0.55)
    fig_tier.update_traces(textinfo="percent+label", textfont_size=11)
    fig_tier.update_layout(showlegend=False, margin=dict(l=0,r=0,t=10,b=0), height=240,
                           paper_bgcolor="white")
    st.plotly_chart(fig_tier, use_container_width=True)

with c4:
    st.markdown('<div class="section-header">Payment methods</div>', unsafe_allow_html=True)
    pay_cnt = df["Payment Method"].value_counts().reset_index()
    pay_cnt.columns = ["Method","Count"]
    fig_pay = px.pie(pay_cnt, names="Method", values="Count",
                     color_discrete_sequence=PAY_COLORS, hole=0.55)
    fig_pay.update_traces(textinfo="percent", textfont_size=11)
    fig_pay.update_layout(legend=dict(font_size=10, orientation="v"),
                          margin=dict(l=0,r=0,t=10,b=0), height=240,
                          paper_bgcolor="white")
    st.plotly_chart(fig_pay, use_container_width=True)

with c5:
    st.markdown('<div class="section-header">Top nationalities</div>', unsafe_allow_html=True)
    nat_top = df["Nationality"].value_counts().head(8).reset_index()
    nat_top.columns = ["Nationality","Count"]
    fig_nat = px.bar(nat_top, x="Count", y="Nationality", orientation="h",
                     color_discrete_sequence=[LULU_RED])
    fig_nat.update_layout(showlegend=False, margin=dict(l=0,r=20,t=10,b=0),
                          height=240, plot_bgcolor="white", paper_bgcolor="white",
                          xaxis=dict(showgrid=True, gridcolor="#f0f0f0"),
                          yaxis=dict(autorange="reversed"))
    st.plotly_chart(fig_nat, use_container_width=True)

# ── Row 3: Monthly trend + Churn by tier + NPS by segment ─────────────────────
c6, c7, c8 = st.columns(3)

with c6:
    st.markdown('<div class="section-header">Monthly transaction trend</div>', unsafe_allow_html=True)
    df_t = df.copy()
    df_t["Month"] = df_t["Transaction Date"].dt.to_period("M").astype(str)
    monthly = df_t.groupby("Month").agg(
        Transactions=("Customer ID","count"),
        Avg_Spend=("Net Spend (AED)","mean")
    ).reset_index()
    fig_trend = make_subplots(specs=[[{"secondary_y": True}]])
    fig_trend.add_trace(go.Bar(x=monthly["Month"], y=monthly["Transactions"],
                                name="Transactions", marker_color=LULU_RED+"88"), secondary_y=False)
    fig_trend.add_trace(go.Scatter(x=monthly["Month"], y=monthly["Avg_Spend"].round(0),
                                   name="Avg spend (AED)", mode="lines+markers",
                                   line=dict(color=LULU_DARK, width=2),
                                   marker=dict(size=5)), secondary_y=True)
    fig_trend.update_layout(margin=dict(l=0,r=0,t=10,b=0), height=240,
                            plot_bgcolor="white", paper_bgcolor="white",
                            legend=dict(font_size=10, orientation="h", y=-0.25),
                            xaxis=dict(tickangle=45, tickfont_size=10))
    fig_trend.update_yaxes(title_text="Transactions", secondary_y=False, gridcolor="#f0f0f0")
    fig_trend.update_yaxes(title_text="Avg Spend (AED)", secondary_y=True, showgrid=False)
    st.plotly_chart(fig_trend, use_container_width=True)

with c7:
    st.markdown('<div class="section-header">Churn risk by loyalty tier</div>', unsafe_allow_html=True)
    churn_tbl = df.groupby(["Loyalty Tier","Churn Risk"]).size().reset_index(name="Count")
    churn_colors = {"Low":"#639922","Medium":"#EF9F27","High":"#E24B4A"}
    fig_churn = px.bar(churn_tbl, x="Loyalty Tier", y="Count", color="Churn Risk",
                       color_discrete_map=churn_colors, barmode="stack",
                       category_orders={"Loyalty Tier":["Blue","Silver","Gold","Platinum"]})
    fig_churn.update_layout(showlegend=True, margin=dict(l=0,r=0,t=10,b=0),
                             height=240, plot_bgcolor="white", paper_bgcolor="white",
                             legend=dict(font_size=10, orientation="h", y=-0.25),
                             xaxis_title="", yaxis=dict(gridcolor="#f0f0f0"))
    st.plotly_chart(fig_churn, use_container_width=True)

with c8:
    st.markdown('<div class="section-header">NPS score by segment</div>', unsafe_allow_html=True)
    nps_box = df[["Customer Segment","NPS Score"]]
    fig_nps = px.box(nps_box, x="Customer Segment", y="NPS Score",
                     color="Customer Segment", color_discrete_map=SEG_COLORS,
                     category_orders={"Customer Segment":["Budget","Regular","Premium","Wholesale","Corporate"]})
    fig_nps.update_layout(showlegend=False, margin=dict(l=0,r=0,t=10,b=0),
                          height=240, plot_bgcolor="white", paper_bgcolor="white",
                          xaxis_title="", yaxis=dict(gridcolor="#f0f0f0", range=[0,11]))
    st.plotly_chart(fig_nps, use_container_width=True)

# ── Row 4: Product category + Store zone + Age histogram ──────────────────────
c9, c10, c11 = st.columns(3)

with c9:
    st.markdown('<div class="section-header">Product category volume</div>', unsafe_allow_html=True)
    cat_cnt = df["Product Category"].value_counts().reset_index()
    cat_cnt.columns = ["Category","Count"]
    fig_cat = px.bar(cat_cnt, x="Count", y="Category", orientation="h",
                     color="Count", color_continuous_scale=["#FAEEDA","#CC0000"])
    fig_cat.update_layout(showlegend=False, coloraxis_showscale=False,
                          margin=dict(l=0,r=20,t=10,b=0), height=320,
                          plot_bgcolor="white", paper_bgcolor="white",
                          xaxis=dict(showgrid=True, gridcolor="#f0f0f0"),
                          yaxis=dict(autorange="reversed"))
    st.plotly_chart(fig_cat, use_container_width=True)

with c10:
    st.markdown('<div class="section-header">Transactions by store zone</div>', unsafe_allow_html=True)
    zone_cnt = df["Store Zone"].value_counts().reset_index()
    zone_cnt.columns = ["Zone","Count"]
    fig_zone = px.pie(zone_cnt, names="Zone", values="Count",
                      color_discrete_sequence=px.colors.qualitative.Set2, hole=0.4)
    fig_zone.update_traces(textinfo="percent", textfont_size=10)
    fig_zone.update_layout(legend=dict(font_size=9),
                           margin=dict(l=0,r=0,t=10,b=0), height=320,
                           paper_bgcolor="white")
    st.plotly_chart(fig_zone, use_container_width=True)

with c11:
    st.markdown('<div class="section-header">Customer age distribution</div>', unsafe_allow_html=True)
    fig_age = px.histogram(df, x="Age", nbins=25,
                           color_discrete_sequence=[LULU_RED],
                           opacity=0.8)
    fig_age.update_layout(margin=dict(l=0,r=0,t=10,b=0), height=320,
                          plot_bgcolor="white", paper_bgcolor="white",
                          showlegend=False, bargap=0.05,
                          xaxis_title="Age", yaxis_title="Count",
                          xaxis=dict(gridcolor="#f0f0f0"),
                          yaxis=dict(gridcolor="#f0f0f0"))
    st.plotly_chart(fig_age, use_container_width=True)

# ── Scatter: Basket vs Loyalty Points ─────────────────────────────────────────
st.markdown('<div class="section-header">Basket size vs loyalty points by segment</div>', unsafe_allow_html=True)
fig_scatter = px.scatter(
    df.sample(min(500, len(df)), random_state=1),
    x="Basket Size (AED)", y="Loyalty Points",
    color="Customer Segment", color_discrete_map=SEG_COLORS,
    size="Visit Freq/Month", size_max=14,
    hover_data=["Full Name","Nationality","Churn Risk","NPS Score"],
    opacity=0.7,
)
fig_scatter.update_layout(
    margin=dict(l=0,r=0,t=10,b=0), height=320,
    plot_bgcolor="white", paper_bgcolor="white",
    legend=dict(orientation="h", y=-0.15),
    xaxis=dict(gridcolor="#f0f0f0", tickformat=","),
    yaxis=dict(gridcolor="#f0f0f0", tickformat=","),
)
st.plotly_chart(fig_scatter, use_container_width=True)

# ── Raw data table ─────────────────────────────────────────────────────────────
st.markdown('<div class="section-header">Raw customer data</div>', unsafe_allow_html=True)
show_cols = ["Customer ID","Full Name","Nationality","Customer Segment","Customer Type",
             "Basket Size (AED)","Net Spend (AED)","Payment Method",
             "Loyalty Tier","Loyalty Points","NPS Score","Churn Risk","Transaction Date"]
st.dataframe(
    df[show_cols].sort_values("Net Spend (AED)", ascending=False).reset_index(drop=True),
    use_container_width=True,
    height=340,
)

csv = df[show_cols].to_csv(index=False).encode("utf-8")
st.download_button("⬇ Download filtered data as CSV", csv,
                   "lulu_dso_filtered.csv", "text/csv")

st.markdown("---")
st.caption("LuLu Hypermart DSO · Synthetic data for demonstration purposes only · Built with Streamlit")
