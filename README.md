# Improvado_Home_Assessment

A Power BI recreation of the Improvado "Executive Summary" marketing dashboard, built on synthetic data I generated myself for the Home Assessment for the Junior Analyst role at Improvado.
 
**Author:** Fernando Arturo Araiza Sixtos
 
| | |
|---|---|
| 🎥 **Video walkthrough (1–2 min)** | https://www.loom.com/share/c75ffc7f9dab4dcdbe4af07fb72b2268 |
| 📊 **Power BI file** | [`dashboard/Improvado_Home_Assessment.pbix`](dashboard/Improvado_Home_Assessment.pbix) |
| 📄 **PDF export** | [`dashboard/Improvado_Home_Assessment.pdf`](dashboard/Improvado_Home_Assessment.pdf) |
 
> **Note on publishing:** Power BI's "Publish to web" is controlled by a tenant admin setting that isn't available on my account, so the dashboard is delivered as an exported `.pbix` and PDF. 
 
![Executive Summary](screenshots/executive-summary.png)
 
---
 
## Purpose
 
The dashboard gives marketing leaders a one-screen view of cross-channel paid and organic performance: how much was spent, how much reach and engagement it bought, and how efficiently it converted. It is meant to answer three questions quickly:
 
1. **Is anything moving?** (KPI cards)
2. **When did it move?** (monthly chart)
3. **Who is responsible?** (channel, source and campaign tables)
 
## What each widget shows
 
| Widget | What it shows | Why it matters |
|---|---|---|
| **Filters** (top bar) | Data source, channel, campaign, ad set and date range. The first four narrow each other. | Lets anyone drill from the whole portfolio to a single ad set. |
| **8 KPI cards** | Spend, CPM, CTR, CPC, Video Views, Impressions, Conversions, Conversion Rate, each with a trend sparkline and a change vs. the previous period of the same length. | A quick health check. Cost metrics (CPM, CPC) flip color because a rise is bad. |
| **Impressions by channel** | Monthly impressions per channel. | Shows trends and seasonality, and when a change started. |
| **Channel Performance** | Impressions and CTR by channel, with % change. | Where volume and engagement come from. |
| **Data Source Performance** | Same metrics by platform (Facebook, LinkedIn, Bing, etc.). | Finds the platform behind a channel-level change. |
| **Campaign Performance** | Same metrics by campaign. | Separates winners from laggards. |
 
Every total is calculated from the underlying rows. Ratios (CTR, CPM, CPC, conversion rate) are always sums divided by sums, never averages of averages, so cards, tables and chart agree with each other.
 
## How to use it day to day
 
1. Set the **date range** (the default is the full year, 2023).
2. Read the **KPI cards** and their arrows to see what changed vs. the previous period.
3. Use the **line chart** to see when the change happened.
4. Use the **tables** to find which channel, source or campaign drove it.
5. Narrow the **filters** to investigate (for example, choose Paid Social and watch the Data Source list shrink to Facebook and LinkedIn).
 
## Insights (FY2023, vs. 2022)
 
Headline numbers: 83.6M impressions, $1.03M spend, 90.4K conversions, 1.82% CTR, $12.35 CPM, $0.68 CPC, 5.94% conversion rate.
 
- **Paid Search is the efficiency engine.** About 12% of impressions but about 50% of spend and about 61% of conversions. CPA is $9.37, vs. about $19 for Programmatic and $17.83 for Paid Social.
- **Paid Social is stalling, driven by Facebook.** Channel impressions are down 6.2% and CTR is down 5.6%. Facebook's CTR falls from 1.94% in January to 1.46% in December while its CPM rises from $9.48 to $11.52, which looks like creative fatigue.
- **A visible dip in September.** Facebook was paused Sep 12–18, and daily impressions fall from about 30K to about 2.3K.
- **Bing lags Google in search.** Bing's CPA is $13.15, about 55% higher than Google Search Ads 360 at $8.48.
- **Retargeting is the most efficient lever.** Conversion rate is 7.61% vs. 4.26% for prospecting, and CPA is $6.43 vs. $20.40, yet retargeting is only 38% of impressions.
- **Black Friday spike.** Daily impressions average about 412K for Nov 23–28 vs. about 270K the five days before (+53%). November is the peak month.
- **LinkedIn is expensive but converts.** CPA is $27.36 (the highest) with a 10.5% conversion rate and impressions up 27%, so lead quality should be checked before scaling it.
- **Campaigns diverge widely.** Impressions changes range from about −33% to +36%.
 
**Suggested actions:** shift some Bing budget to Google Search Ads 360, refresh Facebook creative, test a larger retargeting share, plan Black Friday earlier, and review the two shrinking campaigns.
 
## Dummy data: thought process
 
I wanted data that looks real and also has something to say, so I wrote a Python script ([`data/generate_marketing_data.py`](data/generate_marketing_data.py)) that creates daily rows per ad set.
 
- **Structure:** 4 channels → 8 data sources → 16 campaigns → 32 ad sets (each campaign has a Prospecting and a Retargeting ad set), from Jan 2022 to Dec 2023. 2022 exists so every metric has a previous period to compare against. About 23K rows.
- **Realistic baselines:** CTR, CPM, conversion rate and video-view rate are set per source. For example, search has high CTR and CPM, programmatic has low CTR and CPM, and LinkedIn has a very high CPM. Organic has no spend.
- **Realistic behavior:** weekday/weekend patterns, seasonality (January dip, summer lull, holiday lift), and random daily noise. Clicks, spend and conversions are derived from impressions, so the metrics stay consistent with each other.
- **A planted story:** a Black Friday spike, Facebook creative fatigue from July 2023, a Facebook budget pause in September, retargeting that converts better than prospecting, and Bing underperforming Google.
- **Campaign drift:** each campaign gets its own growth and CTR drift (from a separate random seed) so the year-over-year changes vary, as they do in a real account.
- **Reproducible:** the script is seeded, so it generates identical files every time.
 
## Data model
 
A star schema with one fact table and two dimensions:
 
- `FactPerformance`: Date, AdSetKey, Impressions, Clicks, Spend, Conversions, VideoViews
- `DimAdSet`: AdSetKey, AdSet, Campaign, DataSource, Channel
- `DimDate`: calendar table built in DAX (marked as the date table)
 
Key DAX measures: base sums, ratio measures (CTR, CPM, CPC, Conversion Rate, CPA), previous-period versions of each (the window of the same length immediately before the selected range), absolute and % change measures, and color measures that drive the green/red arrows.
 
## Repository contents
 
```
├── README.md
├── dashboard/
│   ├── Improvado_Home_Assessment.pbix
│   └── Improvado_Home_Assessment.pdf
├── data/
│   ├── FactPerformance.csv
│   ├── DimAdSet.csv
│   └── generate_marketing_data.py
└── screenshots/
    └── executive-summary.png
```
 
## How to open it
 
1. Open `dashboard/marketing_dashboard.pbix` in Power BI Desktop (free download from Microsoft). The data is already inside the file.
2. To rebuild from scratch: run `python generate_marketing_data.py` (needs `numpy` and `pandas`), load the two CSVs into Power BI, and follow the model above.
 
## Limitations
 
- The data is synthetic, so none of the findings describe a real business.
- There is no revenue field, so CPA is a proxy for profitability, not profit.
- Previous-period comparisons need at least one full prior period of data, so they appear blank for ranges at the very start of the data (2022).
 

