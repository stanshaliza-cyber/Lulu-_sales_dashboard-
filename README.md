# 🛒 LuLu Hypermart DSO — Customer Analytics Dashboard

An interactive Streamlit dashboard for LuLu Hypermart Dubai Silicon Oasis, built on a 1,000-record synthetic customer dataset.

## Features

- **Live filters** — segment, loyalty tier, nationality, churn risk, basket range
- **KPI cards** — customers, avg basket, total spend, NPS, churn count
- **9 interactive charts** — bell curves, bar, donut, scatter, box, histogram, trend line
- **Raw data table** with CSV download

## Charts included

| Chart | Type |
|---|---|
| Average basket by segment | Horizontal bar |
| Basket size distribution | Bell curve (normal PDF overlay) |
| Loyalty tier split | Donut |
| Payment methods | Donut |
| Top nationalities | Horizontal bar |
| Monthly transaction trend | Bar + line (dual axis) |
| Churn risk by tier | Stacked bar |
| NPS score by segment | Box plot |
| Product category volume | Colour-scaled horizontal bar |
| Store zone share | Donut |
| Age distribution | Histogram |
| Basket vs loyalty points | Bubble scatter |

## Local setup

```bash
git clone https://github.com/YOUR_USERNAME/lulu-dso-dashboard
cd lulu-dso-dashboard
pip install -r requirements.txt
streamlit run app.py
```

## Deploy to Streamlit Cloud

1. Push this repo to GitHub (public or private)
2. Go to [share.streamlit.io](https://share.streamlit.io)
3. Click **New app**
4. Select your repo, branch `main`, and file `app.py`
5. Click **Deploy** — live in ~60 seconds

## Project structure

```
lulu-dso-dashboard/
├── app.py                  # Main dashboard
├── requirements.txt        # Python dependencies
├── .streamlit/
│   └── config.toml         # Theme & server config
└── README.md
```

## Data

All data is synthetically generated at runtime using `numpy` and `pandas` with a fixed seed (`42`) — no external files required. The dataset mirrors the demographic and commercial profile of LuLu Hypermart's DSO branch customer base.

---

> Built with [Streamlit](https://streamlit.io) · Plotly · Pandas · SciPy
