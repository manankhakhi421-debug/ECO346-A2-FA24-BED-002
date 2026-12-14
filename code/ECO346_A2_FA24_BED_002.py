# ECO346 Assignment 2 | FA24-BED-002 | Python (run as ONE cell in Jupyter / Colab)
import os
import shutil
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from scipy.cluster.hierarchy import linkage, leaves_list
from scipy.spatial.distance import squareform

# ---------------- SETTINGS ----------------
BASE = "https://raw.githubusercontent.com/rafi-amiruddin/DVTE/main/data/"
FOCUS = "KOR"
MINE = ["KOR", "COG", "IDN", "NLD", "IRN", "PAK"]
BASE_YEAR = 1997   # Figure 3(c): last year before the Asian financial crisis hit Korea's GDP
NAMES = {"KOR": "Korea", "COG": "Congo, Rep.", "IDN": "Indonesia",
         "NLD": "Netherlands", "IRN": "Iran", "PAK": "Pakistan"}
COLORS = {"KOR": "#D55E00", "COG": "#009E73", "IDN": "#CC79A7",
          "NLD": "#0072B2", "IRN": "#E69F00", "PAK": "#000000"}

os.makedirs("figures", exist_ok=True)
plt.rcParams.update({"figure.dpi": 100, "font.size": 10, "svg.fonttype": "none",
                     "axes.spines.top": False, "axes.spines.right": False})


def save(fig, name):
    fig.savefig(f"figures/{name}.svg", bbox_inches="tight")
    plt.show()


def spread(values, gap):
    """Move label positions apart so they do not overlap (order is kept)."""
    s = pd.Series(values, dtype=float).sort_values()
    pos = s.to_numpy().copy()
    for i in range(1, len(pos)):
        pos[i] = max(pos[i], pos[i - 1] + gap)
    pos -= (pos - s.to_numpy()).mean()
    return dict(zip(s.index, pos))


def hp_trend(series, lam=100):
    """Hodrick-Prescott trend: solves (I + lam * D'D) trend = series."""
    n = len(series)
    D = np.diff(np.eye(n), n=2, axis=0)
    return pd.Series(np.linalg.solve(np.eye(n) + lam * D.T @ D, series.to_numpy()),
                     index=series.index)


# =====================================================================
# DATA: cross-section (Q1-Q2) and panel (Q3-Q4)
# =====================================================================
IND = ["gdppc_ppp", "life_exp", "u5mr", "ter_gross",
       "internet", "lfp_female", "fertility", "urban"]

wdi = pd.read_csv(BASE + "wdi_multi.csv")
cross = (wdi[wdi["year"].between(2019, 2024)]
         .sort_values(["iso3", "year"])
         .groupby("iso3")[IND].last()      # latest non-missing value of EACH indicator
         .dropna())
print("Cross-section countries:", len(cross))
assert len(cross) == 137, "Expected 137 countries"
assert set(MINE) <= set(cross.index), "One of your countries is missing"

mpd = pd.read_csv(BASE + "mpd2023.csv")
mpd = mpd[mpd["year"].between(1950, 2022)]
panel = mpd.pivot(index="year", columns="countrycode", values="gdppc")
panel = panel.reindex(range(1950, 2023)).dropna(axis=1)
panel = panel.drop(columns=["RUS", "SUN", "CSK", "YUG"], errors="ignore")
print("Panel countries:", panel.shape[1])
assert panel.shape[1] == 141, "Expected 141 countries"
assert set(MINE) <= set(panel.columns), "One of your countries is missing"

# =====================================================================
# QUESTION 1: three composite indices and world ranks
# =====================================================================
def goalpost(x, lo, hi):
    return ((x - lo) / (hi - lo)).clip(0, 1)


sc = pd.DataFrame(index=cross.index)
sc["GDP (log)"] = goalpost(np.log(cross["gdppc_ppp"]), np.log(100), np.log(75000))
sc["Life exp."] = goalpost(cross["life_exp"], 20, 85)
sc["Child survival"] = goalpost(cross["u5mr"], 200, 0)     # reversed
sc["Tertiary"] = goalpost(cross["ter_gross"], 0, 100)
sc["Internet"] = goalpost(cross["internet"], 0, 100)
sc["Women LFP"] = goalpost(cross["lfp_female"], 0, 100)

first5 = sc.columns[:5]
idx = pd.DataFrame({
    "I1": sc[first5].mean(axis=1),
    "I2": sc[first5].prod(axis=1) ** (1 / 5),
    "I3": sc.mean(axis=1),
})
ranks = idx.rank(ascending=False, method="min").astype(int)
mine_r = ranks.loc[MINE]

# Figure 1: slopegraph
fig, ax = plt.subplots(figsize=(10, 7))
x = [0, 1, 2]
span = mine_r.values.max() - mine_r.values.min()
left = spread(mine_r["I1"].to_dict(), max(span * 0.04, 3))
right = spread(mine_r["I3"].to_dict(), max(span * 0.04, 3))
for c in MINE:
    y = mine_r.loc[c, ["I1", "I2", "I3"]].to_numpy()
    ax.plot(x, y, "-o", color=COLORS[c], lw=3 if c == FOCUS else 1.8)
    ax.text(-0.08, left[c], f"{NAMES[c]}  {y[0]}", ha="right", va="center", color=COLORS[c])
    ax.text(2.08, right[c], f"{y[2]}  {NAMES[c]}", ha="left", va="center", color=COLORS[c])
    ax.annotate(str(y[1]), (1, y[1]), xytext=(5, 5), textcoords="offset points",
                color=COLORS[c], fontsize=9)
ax.set_xticks(x, ["I1\narithmetic, 5 scores", "I2\ngeometric, 5 scores",
                  "I3\narithmetic, 6 scores\n(+ women's LFP)"])
ax.set_xlim(-0.75, 2.75)
ax.invert_yaxis()
ax.set_yticks([])
ax.spines["left"].set_visible(False)
ax.set_title("Figure 1. World rank under three indices (1 = highest, 137 countries)", loc="left")
save(fig, "figure1_slopegraph")

# =====================================================================
# QUESTION 2: correlations and country profiles
# =====================================================================
corr_data = cross[IND].copy()
corr_data["gdppc_ppp"] = np.log(corr_data["gdppc_ppp"])
corr = corr_data.corr(method="spearman")

# Cluster so that positively related indicators are neighbours
dist = squareform((1 - corr).to_numpy(), checks=False)
order = leaves_list(linkage(dist, method="average", optimal_ordering=True))
cm = corr.iloc[order, order]

labels = {"gdppc_ppp": "GDP pc (log)", "life_exp": "Life expectancy",
          "u5mr": "Under-5 mortality", "ter_gross": "Tertiary enrol.",
          "internet": "Internet use", "lfp_female": "Women LFP",
          "fertility": "Fertility", "urban": "Urban share"}
ticks = [labels[c] for c in cm.columns]

fig, ax = plt.subplots(figsize=(8.5, 7))
im = ax.imshow(cm, cmap="RdBu_r", vmin=-1, vmax=1)
ax.set_xticks(range(8), ticks, rotation=45, ha="right")
ax.set_yticks(range(8), ticks)
for i in range(8):
    for j in range(8):
        v = cm.iloc[i, j]
        ax.text(j, i, f"{v:.2f}", ha="center", va="center",
                fontsize=9, color="white" if abs(v) > 0.6 else "black")
fig.colorbar(im, ax=ax, shrink=0.8, label="Spearman correlation")
ax.set_title("Figure 2a. Rank correlations, 137 countries", loc="left")
save(fig, "figure2a_heatmap")

# Figure 2b: small multiples, Pakistan shown as grey reference
fig, axes = plt.subplots(2, 3, figsize=(12, 7), sharex=True, sharey=True)
ypos = np.arange(sc.shape[1])
for ax, c in zip(axes.flat, MINE):
    ax.barh(ypos, sc.loc[c], color=COLORS[c] if c != "PAK" else "#555555")
    if c != "PAK":
        ax.plot(sc.loc["PAK"], ypos, "|", color="black", ms=16, mew=2.5)
    for k, v in enumerate(sc.loc[c]):
        ax.text(v + 0.02, k, f"{v:.2f}", va="center", fontsize=8)
    ax.set_title(NAMES[c])
    ax.set_xlim(0, 1.18)
axes[0, 0].set_yticks(ypos, sc.columns)
axes[0, 0].invert_yaxis()
fig.suptitle("Figure 2b. Goalpost scores (0-1); black tick = Pakistan")
fig.tight_layout()
save(fig, "figure2b_profiles")

# =====================================================================
# QUESTION 3: focus country, four views
# =====================================================================
y = panel[FOCUS]
ly = np.log(y)
ma = ly.rolling(5, center=True).mean()      # undefined for first/last two years
hp = hp_trend(ly, lam=100)
growth = 100 * (ly.loc[2022] - ly.loc[1950]) / 72

fig, axes = plt.subplots(2, 2, figsize=(12, 8))
a, b, c_, d = axes.flat
a.plot(y.index, y, color=COLORS[FOCUS])
a.set_title("(a) Level, linear axis")
a.set_ylabel("GDP per capita (2011 int. $)")
b.plot(y.index, y, color=COLORS[FOCUS])
b.set_yscale("log")
ticks_ = [1000, 2000, 5000, 10000, 20000, 40000]
b.set_yticks(ticks_, [f"{t:,}" for t in ticks_])
b.set_title("(b) Level, log axis")
index_ = 100 * y / y.loc[BASE_YEAR]
c_.plot(y.index, index_, color=COLORS[FOCUS])
c_.axhline(100, color="grey", lw=0.8, ls="--")
c_.axvline(BASE_YEAR, color="grey", lw=0.8, ls="--")
c_.set_title(f"(c) Index, {BASE_YEAR} = 100")
d.plot(ly.index, ly, color="grey", lw=1, label="log GDP pc")
d.plot(ma.index, ma, color="#0072B2", lw=2, label="Centered 5-year MA")
d.plot(hp.index, hp, color="#D55E00", lw=2, ls="--", label="HP trend (λ = 100)")
d.set_title("(d) Trend and cycle (natural log)")
d.legend(frameon=False)
fig.suptitle(f"Figure 3. {NAMES[FOCUS]}: GDP per capita, 1950-2022")
fig.tight_layout()
save(fig, "figure3_four_views")

# =====================================================================
# QUESTION 4: trajectories, event time, sigma convergence
# =====================================================================
# Figure 4a
fig, ax = plt.subplots(figsize=(11, 7))
ax.plot(panel.index, panel.values, color="#cccccc", lw=0.6, zorder=1)
end = spread(np.log(panel.loc[2022, MINE]).to_dict(), 0.19)
for c in MINE:
    ax.plot(panel.index, panel[c], color=COLORS[c], lw=2.2, zorder=3)
    ax.annotate(NAMES[c], xy=(2022, panel.loc[2022, c]), xytext=(2025, np.exp(end[c])),
                color=COLORS[c], va="center",
                arrowprops=dict(arrowstyle="-", color=COLORS[c], lw=0.7))
ax.set_yscale("log")
ticks_ = [500, 1000, 2000, 5000, 10000, 20000, 50000, 100000]
ax.set_yticks(ticks_, [f"{t:,}" for t in ticks_])
ax.set_xlim(1950, 2036)
ax.set_xticks(range(1950, 2021, 10))
ax.set_ylabel("GDP per capita (2011 int. $, log scale)")
ax.set_title("Figure 4a. 141 countries, 1950-2022 (grey), with my six highlighted", loc="left")
save(fig, "figure4a_trajectories")

# Figure 4b: event time around the doubling year
doubling = {}
for c in MINE:
    hit = panel.index[panel[c] >= 2 * panel.loc[1950, c]]
    doubling[c] = int(hit[0]) if len(hit) else None

fig, ax = plt.subplots(figsize=(11, 6.5))
ends = {}
for c, t0 in doubling.items():
    if t0 is None:
        print(NAMES[c], "never doubled its 1950 GDP per capita")
        continue
    w = panel.loc[max(1950, t0 - 10):min(2022, t0 + 25), c]
    t = w.index - t0
    v = 100 * w / panel.loc[t0, c]
    ax.plot(t, v, color=COLORS[c], lw=3 if c == FOCUS else 1.8)
    ends[c] = (t[-1], v.iloc[-1])
ylo, yhi = ax.get_ylim()
lab = spread({c: e[1] for c, e in ends.items()}, (yhi - ylo) * 0.045)
for c, (tx, vy) in ends.items():
    ax.annotate(f"{NAMES[c]} (t=0: {doubling[c]})", xy=(tx, vy), xytext=(27, lab[c]),
                color=COLORS[c], va="center",
                arrowprops=dict(arrowstyle="-", color=COLORS[c], lw=0.7))
ax.axvline(0, color="grey", lw=0.8, ls="--")
ax.axhline(100, color="grey", lw=0.8, ls="--")
ax.set_xlim(-10, 40)
ax.set_xticks(range(-10, 26, 5))
ax.set_xlabel("Years from doubling year (t = 0)")
ax.set_ylabel("GDP per capita, index (t = 0 is 100)")
ax.set_title("Figure 4b. Before and after doubling 1950 income", loc="left")
save(fig, "figure4b_event_time")

# Figure 4c: sigma convergence (sample SD, n-1)
sd6 = np.log(panel[MINE]).std(axis=1, ddof=1)
sd_all = np.log(panel).std(axis=1, ddof=1)

fig, ax = plt.subplots(figsize=(10, 5.5))
ax.plot(sd6.index, sd6, color="#D55E00", lw=2.5)
ax.plot(sd_all.index, sd_all, color="grey", lw=2.5)
ax.text(2023, sd6.loc[2022], "My six", color="#D55E00", va="center")
ax.text(2023, sd_all.loc[2022], "All 141", color="grey", va="center")
ax.set_xlim(1950, 2030)
ax.set_ylabel("SD of log GDP per capita")
ax.set_title("Figure 4c. Sigma convergence, 1950-2022", loc="left")
save(fig, "figure4c_sigma")

# =====================================================================
# ALL NUMBERS FOR THE GOOGLE FORM AND WRITTEN ANSWERS
# =====================================================================
print("\n========== Q1 ==========")
print("World ranks:\n", mine_r.to_string())
print(f"FOCUS ({NAMES[FOCUS]}): I1={ranks.loc[FOCUS,'I1']}, "
      f"I2={ranks.loc[FOCUS,'I2']}, I3={ranks.loc[FOCUS,'I3']}")
print("Mean absolute rank change I1->I2 (six):", round((mine_r.I2 - mine_r.I1).abs().mean(), 2))
print("Mean absolute rank change I1->I3 (six):", round((mine_r.I3 - mine_r.I1).abs().mean(), 2))

print("\n========== Q2 ==========")
avg_abs = (corr.abs().sum() - 1) / 7
print("Mean |correlation| with the other seven:\n", avg_abs.sort_values().round(3).to_string())
print("LEAST CORRELATED:", avg_abs.idxmin())
print("\nCorrelations of the least correlated indicator:\n",
      corr[avg_abs.idxmin()].round(2).to_string())
print("\nGoalpost scores:\n", sc.loc[MINE].round(2).to_string())

print("\n========== Q3 ==========")
print("Base year:", BASE_YEAR)
print(f"Average annual growth 1950-2022: {growth:.2f}")
print(f"GDP pc 1950: {y.loc[1950]:,.0f} | 2022: {y.loc[2022]:,.0f} | ratio: {y.loc[2022]/y.loc[1950]:.1f}")
print(pd.DataFrame({"log GDP": ly, "MA5": ma, "HP": hp}).loc[2018:2022].round(4).to_string())

print("\n========== Q4 ==========")
print("Doubling years:", doubling)
print(f"FOCUS doubling year: {doubling[FOCUS]}")
print(f"SD six countries 1950: {sd6.loc[1950]:.2f} | 2022: {sd6.loc[2022]:.2f}")
print(f"SD all 141      1950: {sd_all.loc[1950]:.2f} | 2022: {sd_all.loc[2022]:.2f}")

shutil.make_archive("ECO346_figures", "zip", "figures")
print("\nDone. SVG files are in figures/ and zipped as ECO346_figures.zip")
