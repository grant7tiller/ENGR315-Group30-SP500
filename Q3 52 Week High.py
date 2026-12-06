"""ENGR 315 Group 30 - Q3: Company size and proximity to the 52-week high."""

import os
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from scipy.stats import ttest_ind, mannwhitneyu, spearmanr

# Find the repo's main folder (the one containing data/), whether this file
# sits in the main folder or one level down in a subfolder.
# This lets the script run correctly no matter which folder the terminal is in.
SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
if os.path.isdir(os.path.join(SCRIPT_DIR, "data")):
    BASE_DIR = SCRIPT_DIR
else:
    BASE_DIR = os.path.dirname(SCRIPT_DIR)
DATA_PATH = os.path.join(BASE_DIR, "data", "constituents-financials.csv")
FIG_DIR = os.path.join(BASE_DIR, "figures")

# Load the same S&P 500 CSV used for our proposal.
data = pd.read_csv(DATA_PATH)
total_companies = len(data)

# Remove rows without a usable price, 52-week high, or market cap.
for col in ["Price", "52 Week High", "Market Cap"]:
    data[col] = pd.to_numeric(data[col], errors="coerce")
data = data.dropna(subset=["Price", "52 Week High", "Market Cap"])
data = data[(data["Price"] > 0) & (data["52 Week High"] > 0) & (data["Market Cap"] > 0)].copy()

# Main comparison variable: how close the current price is to the 52-week high.
# 100% means the stock is trading at its high for the year.
data["Pct of High"] = 100 * data["Price"] / data["52 Week High"]

# Split companies into larger and smaller halves at the median market cap.
median_cap = data["Market Cap"].median()
larger = data[data["Market Cap"] > median_cap]["Pct of High"]
smaller = data[data["Market Cap"] <= median_cap]["Pct of High"]

n1 = len(larger)
n2 = len(smaller)
if n1 < 2 or n2 < 2:
    raise ValueError("Both groups must have at least two companies.")

# Summary statistics for each half.
mean1, mean2 = larger.mean(), smaller.mean()
std1, std2 = larger.std(), smaller.std()
median1, median2 = larger.median(), smaller.median()
iqr1 = larger.quantile(0.75) - larger.quantile(0.25)
iqr2 = smaller.quantile(0.75) - smaller.quantile(0.25)

# Welch's t-test: do the two halves have different mean % of 52-week high?
t_stat, t_p = ttest_ind(larger, smaller, equal_var=False)

# Mann-Whitney as a check, because the % of high is skewed to the left
# (most stocks sit near 100%, with a long tail of stocks far below their highs).
u_stat, u_p = mannwhitneyu(larger, smaller, alternative="two-sided")

# Effect sizes from our Phase I plan.
# Positive values mean the larger half tends to trade closer to its high.
pooled_std = np.sqrt(((n1 - 1) * std1**2 + (n2 - 1) * std2**2) / (n1 + n2 - 2))
cohens_d = (mean1 - mean2) / pooled_std
rank_biserial = (2 * u_stat / (n1 * n2)) - 1

# Spearman correlation using every company (no split), which keeps the full
# size information instead of only "larger" vs. "smaller."
rho, rho_p = spearmanr(data["Market Cap"], data["Pct of High"])

# Companies furthest from their highs (helps explain the outliers in the plots).
lowest = data.sort_values("Pct of High").head(5)

print("Q3: Company size compared with proximity to the 52-week high")
print("Total companies in CSV:", total_companies)
print("Companies used after filtering:", len(data))
print("Companies removed (missing price, 52-week high, or market cap):",
      total_companies - len(data))
print(f"Median market cap used for the split: ${median_cap / 1e9:.2f} billion")
print("\n                            Larger half    Smaller half")
print(f"Number of companies:        {n1:11d}    {n2:12d}")
print(f"Mean % of 52-week high:     {mean1:11.2f}    {mean2:12.2f}")
print(f"Median % of 52-week high:   {median1:11.2f}    {median2:12.2f}")
print(f"Standard deviation:         {std1:11.2f}    {std2:12.2f}")
print(f"IQR:                        {iqr1:11.2f}    {iqr2:12.2f}")
print(f"\nMean difference (larger - smaller): {mean1 - mean2:.2f} percentage points")
print(f"Welch t-test: t = {t_stat:.4f}, p = {t_p:.6g}")
print(f"Mann-Whitney: U = {u_stat:.1f}, p = {u_p:.6g}")
print(f"Cohen's d = {cohens_d:.3f}")
print(f"Rank-biserial correlation = {rank_biserial:.3f}")
print(f"Spearman rho (all companies) = {rho:.3f}, p = {rho_p:.6g}")

print("\nFive companies furthest below their 52-week high:")
for _, row in lowest.iterrows():
    print(f"  {row['Symbol']:6s} {row['Name'][:30]:30s} "
          f"price ${row['Price']:.2f}, high ${row['52 Week High']:.2f}, "
          f"{row['Pct of High']:.1f}% of high")

# Report conclusions from all tests at the same significance level.
alpha = 0.05
print(f"\nConclusions (alpha = {alpha}):")

if t_p < alpha:
    closer = "Larger" if mean1 > mean2 else "Smaller"
    print(f"Welch t-test: Reject H0; {closer} companies trade closer to their highs on average.")
else:
    print("Welch t-test: Fail to reject H0; no significant difference in mean % of high.")

if u_p < alpha:
    closer = "Larger" if median1 > median2 else "Smaller"
    print(f"Mann-Whitney: Reject H0; {closer} companies tend to trade closer to their highs.")
else:
    print("Mann-Whitney: Fail to reject H0; no significant difference in distributions.")

if rho_p < alpha:
    direction = "positive" if rho > 0 else "negative"
    print(f"Spearman: Significant {direction} monotonic relationship between size and % of high.")
else:
    print("Spearman: No significant monotonic relationship between size and % of high.")

# Save the two plots described in our Phase I README.
os.makedirs(FIG_DIR, exist_ok=True)
boxplot_path = os.path.join(FIG_DIR, "q3_pct_high_boxplot.png")
scatter_path = os.path.join(FIG_DIR, "q3_size_scatter.png")

plt.figure(figsize=(7, 5))
plt.boxplot([smaller, larger])
plt.xticks([1, 2], [f"Smaller half (n={n2})", f"Larger half (n={n1})"])
plt.ylabel("Share price as % of 52-week high")
plt.title("Proximity to 52-Week High by Company Size")
plt.tight_layout()
plt.savefig(boxplot_path, dpi=150)
plt.close()

plt.figure(figsize=(7, 5))
plt.scatter(data["Market Cap"] / 1e9, data["Pct of High"], s=12, alpha=0.6)
plt.axvline(median_cap / 1e9, color="gray", linestyle="--",
            label=f"Median market cap (${median_cap / 1e9:.1f}B)")
plt.xscale("log")
plt.xlabel("Market cap (billions of USD, log scale)")
plt.ylabel("Share price as % of 52-week high")
plt.title(f"Company Size vs. Proximity to 52-Week High (Spearman rho = {rho:.2f})")
plt.legend()
plt.tight_layout()
plt.savefig(scatter_path, dpi=150)
plt.close()

print("\nSaved figures/q3_pct_high_boxplot.png")
print("Saved figures/q3_size_scatter.png")
