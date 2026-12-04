"""Generates dummy marketing data for the Power BI dashboard.
Outputs: FactPerformance.csv (one row per ad set per day) and DimAdSet.csv.
Seeded, so every run produces identical files.
The data carries a deliberate story (see STORY below) so the dashboard has something to say."""
import numpy as np, pandas as pd

rng = np.random.default_rng(42)
rng_trend = np.random.default_rng(7)   # separate stream: per-campaign growth drift, so the base noise stays unchanged
days = pd.date_range("2022-01-01", "2023-12-31")
t = np.arange(len(days))                      # day index
month = days.month.values
dow = days.dayofweek.values

# ---- Hierarchy: Channel > Data Source > Campaign > Ad Set (8 sources x 2 campaigns x 2 ad sets = 32) ----
SOURCES = [("Amazon Ad Server (Sizmek)", "Programmatic"), ("StackAdapt", "Programmatic"),
           ("Google Display & Video 360", "Programmatic"), ("Google Search Ads 360", "Paid Search"),
           ("Bing Ads (Microsoft Advertising)", "Paid Search"), ("LinkedIn Ads", "Paid Social"),
           ("Facebook", "Paid Social"), ("Google Analytics (Organic)", "Organic")]
CAMPAIGNS = ["Business-focused zero tolerance architecture", "Persistent 24/7 attitude",
 "Integrated dedicated contingency", "Profound intangible policy", "Centralized modular throughput",
 "Automated uniform software", "Cross-platform static hierarchy", "Networked value-added time-frame",
 "Optimized multi-tasking moratorium", "Streamlined hybrid synergy", "Reactive heuristic frame",
 "Enhanced fifth-generation paradigm", "Open-source mobile standardization",
 "Vision-oriented bifurcated workforce", "Balanced attitude-oriented model", "Realigned scalable contingency"]

# ---- Baselines per data source: daily impressions per ad set, CTR, CPM, conv rate (clicks -> conversions), video view rate ----
BASE = {  # source: (impr, ctr, cpm, cvr, vvr)
 "Amazon Ad Server (Sizmek)":        (26000, .0075, 5.5, .020, .22),
 "StackAdapt":                       (21000, .0090, 6.5, .024, .20),
 "Google Display & Video 360":       (19000, .0070, 7.0, .022, .25),
 "Google Search Ads 360":            ( 9000, .0420, 55.0, .085, 0.0),
 "Bing Ads (Microsoft Advertising)": ( 4500, .0300, 40.0, .050, 0.0),
 "LinkedIn Ads":                     ( 3600, .0095, 34.0, .070, .08),
 "Facebook":                         (17000, .0150, 9.5, .030, .30),
 "Google Analytics (Organic)":       ( 8500, .0220, 0.0, .018, .06)}

# seasonality: Jan dip, summer lull, Nov/Dec holiday lift (per channel strength)
season = {m: v for m, v in zip(range(1, 13), [.88, .92, 1.0, 1.02, 1.04, .97, .90, .92, 1.0, 1.06, 1.22, 1.15])}
def seas(ch, strength):
    return np.array([1 + (season[m] - 1) * strength for m in month])

rows, dim = [], []
for ci, camp in enumerate(CAMPAIGNS):
    src, ch = SOURCES[ci // 2]
    camp_slope = rng_trend.normal(0, .0008)   # campaign-level drift in volume (daily)
    camp_ctr = rng_trend.normal(0, .0002)     # campaign-level drift in CTR (daily)
    for si, kind in enumerate(["Prospecting", "Retargeting"]):
        key = ci * 2 + si + 1
        dim.append((key, f"C{ci+1} {kind}", camp, src, ch))
        impr0, ctr0, cpm0, cvr0, vvr0 = BASE[src]
        camp_f = rng.uniform(.8, 1.25)                      # some campaigns just bigger/better
        scale = (.62 if kind == "Prospecting" else .38) * camp_f   # prospecting gets more reach
        ctr_mult = 1.0 if kind == "Prospecting" else 1.7   # retargeting audiences click more
        cvr_mult = 1.0 if kind == "Prospecting" else 1.9   # and convert more
        # --- Story levers over time ---
        growth = np.ones(len(t)); ctr_t = np.ones(len(t)); cpm_t = np.ones(len(t)); vol_t = np.ones(len(t))
        if ch == "Programmatic":   growth = 1 + t * .0007                     # steady scale-up
        if src == "StackAdapt":    ctr_t = 1 + np.clip(t - 365, 0, None) * .0006   # creative tests improve CTR in 2023
        if ch == "Paid Search":    growth = 1 + t * .0005
        if src == "Bing Ads (Microsoft Advertising)": ctr_t = 1 - np.clip(t - 365, 0, None) * .0004  # slowly eroding
        if src == "Facebook":      # creative fatigue from Jul 2023: CTR down, CPM up, volume down
            fat = np.clip(t - dt if (dt := (pd.Timestamp("2023-07-01") - days[0]).days) else t, 0, None)
            ctr_t = 1 - fat * .0016; cpm_t = 1 + fat * .0012; vol_t = 1 - fat * .0007
        if src == "LinkedIn Ads":  growth = 1 + t * .0004
        if ch == "Organic":        growth = 1 + t * .0009
        # Per-campaign drift so year-over-year changes vary realistically between campaigns
        growth = growth * np.clip(1 + t * (camp_slope + rng_trend.normal(0, .0003)), .35, None)
        ctr_t = ctr_t * np.clip(1 + t * (camp_ctr + rng_trend.normal(0, .0001)), .5, None)
        # Facebook budget pause 12-18 Sep 2023
        pause = np.ones(len(t))
        if src == "Facebook":
            pause[(days >= "2023-09-12") & (days <= "2023-09-18")] = .08
        # Black Friday / Cyber Monday spike (Paid Search & Social & Programmatic)
        bf = np.ones(len(t))
        if ch != "Organic":
            for y in (2022, 2023):
                bf[(days >= f"{y}-11-23") & (days <= f"{y}-11-28")] = 1.6
        wk = np.where(dow >= 5, .82 if ch != "Paid Search" else .7, 1.0)   # B2B-ish search dips on weekends
        if src == "LinkedIn Ads": wk = np.where(dow >= 5, .45, 1.0)          # LinkedIn is a weekday channel
        strength = {"Paid Search": 1.2, "Paid Social": 1.0, "Programmatic": .8, "Organic": .6}[ch]
        impr = impr0 * scale * growth * vol_t * pause * bf * wk * seas(ch, strength) * rng.normal(1, .09, len(t))
        impr = np.maximum(impr, 0).round().astype(int)
        ctr = ctr0 * ctr_mult * ctr_t * rng.normal(1, .06, len(t)) * np.where(bf > 1, 1.12, 1)
        clicks = rng.binomial(impr, np.clip(ctr, 0, .5))
        cpm = cpm0 * cpm_t * rng.normal(1, .05, len(t)) * np.where(bf > 1, 1.18, 1)
        spend = np.round(impr * cpm / 1000, 2)
        cvr = cvr0 * cvr_mult * rng.normal(1, .08, len(t)) * np.where(bf > 1, 1.2, 1)
        conv = rng.binomial(clicks, np.clip(cvr, 0, .6))
        vv = rng.binomial(impr, np.clip(vvr0 * rng.normal(1, .06, len(t)), 0, 1)) if vvr0 else np.zeros(len(t), int)
        rows.append(pd.DataFrame({"Date": days.strftime("%Y-%m-%d"), "AdSetKey": key, "Impressions": impr,
                                  "Clicks": clicks, "Spend": spend, "Conversions": conv, "VideoViews": vv}))

fact = pd.concat(rows, ignore_index=True)
dimdf = pd.DataFrame(dim, columns=["AdSetKey", "AdSet", "Campaign", "DataSource", "Channel"])
fact.to_csv("FactPerformance.csv", index=False)
dimdf.to_csv("DimAdSet.csv", index=False)
print(len(fact), "fact rows,", len(dimdf), "ad sets")
