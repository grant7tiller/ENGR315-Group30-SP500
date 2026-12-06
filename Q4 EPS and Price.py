"""ENGR 315 Group 30 - Q4: Earnings per share and share price."""

import os
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from scipy.stats import linregress, spearmanr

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

# Remove rows without EPS or price. Negative EPS is kept on purpose, so
# companies that reported a loss are still part of the analysis.
data["Earnings/Share"] = pd.to_numeric(data["Earnings/Share"], errors="coerce")
data["Price"] = pd.to_numeric(data["Price"], errors="coerce")
data = data.dropna(subset=["Earnings/Share", "Price"]).reset_index(drop=True)

x = data["Earnings/Share"].to_numpy()
y = data["Price"].to_numpy()
n = len(data)


def fit_line(x_vals, y_vals):
    """Least-squares line y = slope * x + intercept, with R^2 and Pearson r."""
    result = linregress(x_vals, y_vals)
    return result.slope, result.intercept, result.rvalue**2, result.rvalue, result.pvalue


# Fit 1: all companies.
slope, intercept, r2, r, r_p = fit_line(x, y)
rho, rho_p = spearmanr(x, y)

# Residuals: actual price minus the price the line predicts.
predicted = slope * x + intercept
residuals = y - predicted

# Influence diagnostics: Cook's distance for each company.
# Leverage h_i measures how unusual a company's EPS is; Cook's distance combines
# leverage with the size of the residual to measure how much that one company
# moves the fitted line. A common rule of thumb flags D_i > 4/n as influential.
x_mean = x.mean()
leverage = 1 / n + (x - x_mean) ** 2 / np.sum((x - x_mean) ** 2)
p_params = 2  # slope and intercept
mse = np.sum(residuals**2) / (n - p_params)
cooks_d = (residuals**2 / (p_params * mse)) * (leverage / (1 - leverage) ** 2)
threshold = 4 / n
influential = cooks_d > threshold
data["Cooks D"] = cooks_d

# Fit 2 (sensitivity check): refit without the influential companies.
slope2, intercept2, r2_2, r_2, r_p2 = fit_line(x[~influential], y[~influential])
rho2, rho_p2 = spearmanr(x[~influential], y[~influential])

# Typical P/E for comparison: because Price = P/E x EPS, the slope of the line
# should be close to a "typical" P/E across companies.
pe = pd.to_numeric(data["Price/Earnings"], errors="coerce")
median_pe = pe[pe > 0].median()

print("Q4: Earnings per share compared with share price")
print("Total companies in CSV:", total_companies)
print("Companies used after filtering:", n)
print("Companies removed (missing EPS or price):", total_companies - n)
print("Companies with negative EPS (kept):", int((x < 0).sum()))

print("\nFit 1: all companies")
print(f"  Price = {slope:.3f} x EPS + {intercept:.3f}")
print(f"  R^2 = {r2:.4f}")
print(f"  Pearson r = {r:.4f}, p = {r_p:.6g}")
print(f"  Spearman rho = {rho:.4f}, p = {rho_p:.6g}")
print(f"  Median P/E of profitable companies (for comparison): {median_pe:.2f}")

print(f"\nInfluence check: Cook's distance threshold 4/n = {threshold:.4f}")
print(f"Influential companies (D > threshold): {int(influential.sum())}")
print("Five most influential companies:")
top = data.sort_values("Cooks D", ascending=False).head(5)
for _, row in top.iterrows():
    print(f"  {row['Symbol']:6s} {row['Name'][:28]:28s} EPS {row['Earnings/Share']:8.2f}, "
          f"price ${row['Price']:8.2f}, Cook's D = {row['Cooks D']:.3f}")

print(f"\nFit 2: without the {int(influential.sum())} influential companies "
      f"(n = {int((~influential).sum())})")
print(f"  Price = {slope2:.3f} x EPS + {intercept2:.3f}")
print(f"  R^2 = {r2_2:.4f}")
print(f"  Pearson r = {r_2:.4f}, p = {r_p2:.6g}")
print(f"  Spearman rho = {rho2:.4f}, p = {rho_p2:.6g}")

print(f"\nChange in slope: {slope:.3f} -> {slope2:.3f}")
print(f"Change in R^2:   {r2:.4f} -> {r2_2:.4f}")

# Report conclusions at the same significance level as Q2 and Q3.
alpha = 0.05
print(f"\nConclusions (alpha = {alpha}):")
if r_p < alpha:
    print(f"Pearson: Reject H0; EPS and price have a significant linear relationship "
          f"(EPS explains {100 * r2:.1f}% of the variation in price).")
else:
    print("Pearson: Fail to reject H0; no significant linear relationship.")
if rho_p < alpha:
    print("Spearman: Reject H0; higher EPS goes with higher price even without "
          "assuming a straight line.")
else:
    print("Spearman: Fail to reject H0; no significant monotonic relationship.")
print(f"Sensitivity: without influential companies, EPS explains {100 * r2_2:.1f}% "
      f"of the variation in price.")

# Save the three plots described in our Phase I README.
os.makedirs(FIG_DIR, exist_ok=True)
scatter_path = os.path.join(FIG_DIR, "q4_eps_price_fit.png")
resid_path = os.path.join(FIG_DIR, "q4_residuals.png")
compare_path = os.path.join(FIG_DIR, "q4_fit_comparison.png")
x_line = np.linspace(x.min(), x.max(), 100)

# Plot 1: scatter with the fitted line; label the most influential companies.
plt.figure(figsize=(7, 5))
plt.scatter(x, y, s=12, alpha=0.6, label="Companies")
plt.plot(x_line, slope * x_line + intercept, color="black",
         label=f"Fit: Price = {slope:.1f} x EPS + {intercept:.1f}  (R² = {r2:.2f})")
for _, row in top.iterrows():
    plt.annotate(row["Symbol"], (row["Earnings/Share"], row["Price"]),
                 textcoords="offset points", xytext=(5, 5), fontsize=9)
plt.xlabel("Earnings per share (USD)")
plt.ylabel("Share price (USD)")
plt.title("Share Price vs. Earnings per Share")
plt.legend()
plt.tight_layout()
plt.savefig(scatter_path, dpi=150)
plt.close()

# Plot 2: residuals vs. EPS.
plt.figure(figsize=(7, 5))
plt.scatter(x, residuals, s=12, alpha=0.6)
plt.axhline(0, color="black")
plt.xlabel("Earnings per share (USD)")
plt.ylabel("Residual: actual - predicted price (USD)")
plt.title("Residuals of the Price vs. EPS Fit")
plt.tight_layout()
plt.savefig(resid_path, dpi=150)
plt.close()

# Plot 3: the fit with and without the influential companies, side by side.
fig, axes = plt.subplots(1, 2, figsize=(11, 4.5))
axes[0].scatter(x[~influential], y[~influential], s=12, alpha=0.6, label="Kept")
axes[0].scatter(x[influential], y[influential], s=20, color="red",
                label=f"Influential (n={int(influential.sum())})")
axes[0].plot(x_line, slope * x_line + intercept, color="black")
axes[0].set_title(f"All companies: slope = {slope:.1f}, R² = {r2:.2f}")
axes[0].set_xlabel("Earnings per share (USD)")
axes[0].set_ylabel("Share price (USD)")
axes[0].legend()

x_kept = x[~influential]
x_line2 = np.linspace(x_kept.min(), x_kept.max(), 100)
axes[1].scatter(x_kept, y[~influential], s=12, alpha=0.6)
axes[1].plot(x_line2, slope2 * x_line2 + intercept2, color="black")
axes[1].set_title(f"Without influential: slope = {slope2:.1f}, R² = {r2_2:.2f}")
axes[1].set_xlabel("Earnings per share (USD)")
axes[1].set_ylabel("Share price (USD)")
plt.tight_layout()
plt.savefig(compare_path, dpi=150)
plt.close()

print("\nSaved figures/q4_eps_price_fit.png")
print("Saved figures/q4_residuals.png")
print("Saved figures/q4_fit_comparison.png")
