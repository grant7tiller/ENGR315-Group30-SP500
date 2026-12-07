# Exploring Company Size, Dividends, and Stock Prices in the S&P 500

**ENGR 315 – Computational Methods | Team: Group 30**

**Contributors:** Aden Pierce, Grant Tiller, Sawyer Dole

**Quick links:** [Results](#results-answers-to-the-questions) · [Conclusions](#conclusions) · [Individual Reflections](#individual-reflections) · [How to run the code](#how-to-run-the-code) · [Presentation](docs/ENGR315_Group30_Presentation.pdf) · [Proposal](docs/ENGR315_Group30_Project_Proposal.pdf)

---

## Objective and Motivation

We chose the S&P 500 because we are interested in how basic company financials relate to stock prices and valuation. The project also gives us a chance to use Python on real data instead of a made-up example. Our goal is to compare companies at one point in time and see which relationships hold up under testing. We are **not** trying to predict which stocks to buy.

As college students preparing to enter the workforce, we find this project personally interesting because it connects our engineering coursework with financial questions that will become more relevant as we begin earning salaries and planning for the future. Studying company size, earnings, dividends, and stock prices helps us understand the financial terms we encounter in discussions about businesses and investing. For Sawyer, this also connects with an interest in entrepreneurship and eventually owning a business. For our team and peers, the project makes statistics and Python more tangible by applying them to recognizable companies. We want to become more confident interpreting financial data and evaluating claims critically, while recognizing that these analyses alone cannot determine whether a stock is a good investment.

### Dataset

| Item | Details |
|---|---|
| Source | DataHub, *S&P 500 Companies with Financial Information* [1] |
| File | `constituents-financials.csv` (503 companies, 14 columns, ~95 KB) |
| Origin | Company list compiled from Wikipedia; financial measures gathered from Yahoo Finance using Python tools |
| Type | A single snapshot in time (**not** a historical time series) |
| Columns used | Price, Earnings/Share, Price/Earnings, Dividend Yield, Market Cap, 52 Week High |
| Direct download | https://datahub.io/core/s-and-p-500-companies-financials/_r/-/data/constituents-financials.csv |

A copy of the CSV is stored in [`data/`](data/) so the analysis can be reproduced.

### Questions, Expected Form of Answers, and Benefits

| # | Question | Form of the expected answer | Potential benefit |
|---|---|---|---|
| **Q2** | How do P/E ratios differ between dividend-paying and non-dividend-paying companies? | Group sizes, medians, and means; a Welch t-test p-value; a Mann–Whitney p-value; an effect size | Shows whether dividend policy goes along with how highly the market values a company's earnings |
| **Q3** | How does company size relate to proximity to the 52-week stock-price high? | Mean and median % of 52-week high for the larger and smaller halves; Welch t-test and Mann–Whitney p-values; an effect size; Spearman ρ | Shows whether large companies have held up better against their recent highs than smaller ones |
| **Q4** | How does earnings per share relate to current share price? | A fitted line (slope, intercept), R², Pearson r, Spearman ρ, and how the fit changes when influential points are removed | Tests how much of a share price is explained by earnings alone, and how much is left over |

**Questions we considered but did not select**
- **Q1:** How strongly is EBITDA related to market capitalization? (Feasible, but not selected.)
- **Q5:** How do changes in interest rates relate to five-year stock returns? (Not feasible: the dataset has no historical prices, interest rates, or dates.)

---

## Introduction / Context

Definitions of the financial terms used in this project:

- **Share price (Price):** what one share of the company's stock costs.
- **Earnings per share (EPS):** the company's profit divided by its number of shares. A negative value means the company reported a loss.
- **Price/Earnings ratio (P/E):** Price ÷ EPS, or how many dollars investors pay for each $1 of yearly earnings. A higher P/E usually means investors expect more growth.
- **Dividend Yield:** yearly dividend per share ÷ share price, as a percentage. A yield of 0 means the company pays no dividend.
- **Market capitalization (Market Cap):** share price × number of shares, a common measure of company size.
- **52 Week High:** the highest price the stock reached in the previous year.

Because P/E = Price ÷ EPS, Price is equal to P/E × EPS. This ties Q4 to Q2. In Q4, the slope of Price vs. EPS acts like a "typical" P/E across all companies, and the scatter around the line comes from differences in P/E between companies.

---

## Implementation Details

### General workflow (applies to all questions)

1. Load `constituents-financials.csv` with **pandas**.
2. Check data types and count missing values in each column.
3. Apply the filtering rules for each question (listed below) and report the number of companies (**n**) used in each analysis.
4. Compute the comparison variables with **pandas/NumPy**.
5. Run the statistical tests and fits with **SciPy**; compute Q4's influence diagnostics directly with **NumPy**.
6. Make the figures with **Matplotlib** and save them to [`figures/`](figures/).
7. Use a significance level of **α = 0.05** and report **effect sizes** along with p-values.

**Python packages**

| Package | Purpose |
|---|---|
| `pandas` | Load, clean, filter, and group the data |
| `numpy` | Numerical calculations |
| `matplotlib` | All plots |
| `scipy.stats` | `linregress`, `pearsonr`, `spearmanr`, `ttest_ind` (Welch), `mannwhitneyu` |

---

### Q2: Dividend status vs. P/E ratio

**Data preparation**
- Label each company a **dividend payer** if Dividend Yield > 0, and a **non-payer** if Dividend Yield = 0.
- Keep only valid, positive P/E values (P/E is not meaningful when earnings are zero or negative).
- Report n for each group, and the number of companies removed by filtering.

**Metrics**
- n, mean, median, standard deviation, and interquartile range (IQR) of P/E for each group
- **Welch's t-test** (does not assume equal variances): t statistic and p-value
- **Mann–Whitney U test** as a check, because P/E is strongly right-skewed: U statistic and p-value
- **Effect size:** Cohen's d (for the t-test) and rank-biserial correlation (for Mann–Whitney)
- *Added after initial analysis:* **Welch's t-test on log(P/E)** as a robustness check, because the raw P/E values turned out to be heavily skewed by a few extreme outliers

**Tools:** `scipy.stats.ttest_ind(..., equal_var=False)`, `scipy.stats.mannwhitneyu`, `numpy.log`

**Plots**
- Side-by-side **boxplots** of P/E by dividend status (log-scaled y-axis)
- Overlaid **histograms** of log(P/E) for the two groups, to show the shape and skew of each distribution

---

### Q3: Company size vs. proximity to the 52-week high

**Data preparation**
- Keep companies with valid Price, 52 Week High, and Market Cap.
- Compute **% of 52-week high = 100 × Price / 52 Week High**.
- Split companies into a **larger half** and a **smaller half** at the median Market Cap.
- Report n for each half.

**Metrics**
- n, mean, median, standard deviation, and IQR of % of 52-week high for each half
- **Welch's t-test** and **Mann–Whitney U test** (statistic and p-value for each)
- **Effect size:** Cohen's d and rank-biserial correlation
- **Spearman ρ** between Market Cap and % of 52-week high, using every company (no split), as a supporting check that keeps the full size information

**Tools:** `scipy.stats.ttest_ind(..., equal_var=False)`, `scipy.stats.mannwhitneyu`, `scipy.stats.spearmanr`

**Plots**
- Side-by-side **boxplots** of % of 52-week high for the smaller and larger halves
- **Scatter plot** of log(Market Cap) vs. % of 52-week high

---

### Q4: Earnings per share vs. share price

**Data preparation**
- Remove rows with missing Earnings/Share or Price.
- **Keep negative EPS values**, so companies reporting losses are included.
- Report n.

**Metrics**
- **Simple linear regression** of Price on EPS: slope, intercept, and **R²**
- **Pearson r** (with p-value) and **Spearman ρ** (less affected by extreme values)
- **Residuals** (actual Price − predicted Price) to judge how well a straight line fits
- **Influence diagnostics:** Cook's distance, to find the companies with the most influence on the fitted line
- **Sensitivity check:** fit the line again without the most influential points and compare the slope and R²

**Tools:** `scipy.stats.linregress`, `scipy.stats.spearmanr`, and NumPy for leverage and Cook's distance

*Changed from the Phase I plan:* we originally planned to use `statsmodels` for Cook's distance. We computed it directly with NumPy instead (the formulas are in the code), which removes a dependency, and we checked that the results match `statsmodels` exactly.

**Plots**
- **Scatter plot** of EPS (x) vs. Price (y) with the fitted line, with extreme companies labeled
- **Residual plot** (residual vs. EPS)
- Scatter plots of the fit **with and without** the influential points, side by side

Log axes are not used here, because negative EPS values cannot be log-transformed.

---

### Preliminary plots (from the proposal)

These quick exploratory views from the proposal showed that the data supports each question. The full analysis is in [Results](#results-answers-to-the-questions).

| Q4: EPS vs. share price | Q2: P/E by dividend status | Q3: % of 52-week high by size |
|---|---|---|
| ![EPS vs price](figures/prelim_eps_vs_price.png) | ![P/E by dividend](figures/prelim_pe_by_dividend.png) | ![52-week high by size](figures/prelim_52wk_by_size.png) |

### Code structure

Each question has its own Python file. All of them follow the same pattern: load the CSV, filter it, compute the metrics, run the tests, print the results, and save the figures. `run_all.py` is the top-level script that runs all three in order, which is what we use for the live demo.

```mermaid
flowchart LR
    A[data/constituents-financials.csv] --> R[run_all.py]
    R --> Q2[Q2 Dividends.py]
    R --> Q3[Q3 52 Week High.py]
    R --> Q4[Q4 EPS and Price.py]
    Q2 --> O[Statistics and test results printed to the terminal]
    Q3 --> O
    Q4 --> O
    Q2 --> F[PNG figures saved to figures/]
    Q3 --> F
    Q4 --> F
```

| File | What it does |
|---|---|
| `run_all.py` | Runs the three question scripts in order |
| `Q2 Dividends.py` | Q2: compares P/E ratios of dividend payers and non-payers |
| `Q3 52 Week High.py` | Q3: compares how close larger and smaller companies trade to their 52-week highs |
| `Q4 EPS and Price.py` | Q4: fits share price against EPS and checks which companies drive the fit |
| `requirements.txt` | Python packages needed to run the code |
| `data/constituents-financials.csv` | The dataset |
| `figures/` | All plots, including the ones the scripts generate |
| `docs/` | The project proposal and the presentation |

Every script finds the `data/` folder relative to its own location, so it can be run from any terminal folder, and still works if the scripts are moved into a subfolder.

### Key code snippets

**Q3: splitting companies by size and comparing the two halves.** The comparison variable is computed for every company, then the median market cap splits the data in two:

```python
data["Pct of High"] = 100 * data["Price"] / data["52 Week High"]

median_cap = data["Market Cap"].median()
larger = data[data["Market Cap"] > median_cap]["Pct of High"]
smaller = data[data["Market Cap"] <= median_cap]["Pct of High"]

t_stat, t_p = ttest_ind(larger, smaller, equal_var=False)       # Welch's t-test
u_stat, u_p = mannwhitneyu(larger, smaller, alternative="two-sided")
rho, rho_p = spearmanr(data["Market Cap"], data["Pct of High"])  # no split
```

**Q4: Cook's distance computed directly with NumPy.** Leverage measures how unusual a company's EPS is. Cook's distance combines leverage with the size of the residual to measure how far one company moves the fitted line:

```python
leverage = 1 / n + (x - x_mean) ** 2 / np.sum((x - x_mean) ** 2)
mse = np.sum(residuals**2) / (n - p_params)
cooks_d = (residuals**2 / (p_params * mse)) * (leverage / (1 - leverage) ** 2)
influential = cooks_d > 4 / n    # common rule-of-thumb cutoff
```

### How to run the code

1. Clone the repo or download it as a ZIP, keeping the `data/` folder next to the scripts.
2. Install the required packages:

   ```bash
   python -m pip install -r requirements.txt
   ```

3. Run all three questions at once:

   ```bash
   python run_all.py
   ```

   Or run one question at a time:

   ```bash
   python "Q2 Dividends.py"
   python "Q3 52 Week High.py"
   python "Q4 EPS and Price.py"
   ```

On Windows, `py` can be used in place of `python`. Each script prints its statistics and test results, then saves its plots in `figures/`.

### Limitations

- The CSV has missing values (including Earnings/Share, Price, and P/E), so sample sizes differ by question.
- The data is one snapshot, so we cannot infer cause and effect.
- Differences between industries and a few extreme financial values may influence the results. We will discuss these limitations instead of treating any relationship as universal.
- At least one row appears to contain a data error. Paramount Global is listed at $3.36 per share with a 52-week high of $466 and a market cap of only $1.75 million, which do not fit together. We kept the row so that our filtering rules match the proposal, and we checked that removing it does not change any conclusion (see Q3 and Q4).

---

## Results (Answers to the Questions)

All tests use a significance level of α = 0.05.

### Q2: How do P/E ratios differ between dividend-paying and non-dividend-paying companies?

Out of 503 companies, 458 had a usable positive P/E ratio and a nonnegative dividend yield. The other 45 companies were removed because they were missing data or had a P/E ratio of zero or less, which means they were not profitable and their P/E ratio is not meaningful. Our results therefore apply to profitable companies only. We grouped companies by whether their Dividend Yield was greater than zero.

| Measurement | Pays dividend | No dividend |
|---|---|---|
| Number of companies | 380 | 78 |
| Mean P/E | 28.928 | 124.077 |
| Median P/E | 22.473 | 27.190 |
| Standard deviation | 34.522 | 610.315 |
| IQR | 15.485 | 27.317 |

For the Welch t-test, the null hypothesis was that the two groups have the same population mean P/E ratio. Our alternative was that the means are different.

- **Welch t-test:** t = −1.3764, p = 0.1727. We fail to reject the null hypothesis because p is greater than 0.05. This test did not find a statistically significant difference in the group means.
- **Mann–Whitney U test:** U = 11901, p = 0.0061. We reject the null hypothesis. Non-dividend-paying companies tend to have higher P/E ratios than dividend-paying companies.
- **Welch t-test on log(P/E) (robustness check):** t = −2.6974, p = 0.0084. We reject the null hypothesis. We added this test after seeing that the P/E values were heavily skewed (the no-dividend group's standard deviation is about 18 times larger than the dividend group's). Taking the natural log reduces the effect of extreme values, which is a standard approach for skewed data like this.
- **Effect sizes:** rank-biserial correlation = −0.197 and Cohen's d = −0.376. The negative signs mean dividend-paying companies tend to have lower P/E values. We treat the rank-biserial correlation as our main effect size because it matches the Mann–Whitney test and is not affected much by outliers; it indicates a small effect. Cohen's d depends on the standard deviations, which the outliers inflate, so it is less reliable here.

The median P/E was lower for dividend-paying companies (22.473 versus 27.190). The mean for non-dividend-paying companies was much higher, but its standard deviation was also very large. A few extreme P/E values in that group had a strong effect on the mean and standard deviation, which weakened the raw Welch t-test. Both outlier-resistant methods (the Mann–Whitney test and the log-scale Welch t-test) found a significant difference, so we conclude that the two groups' P/E ratios do differ.

**Figure 1.** P/E ratios by dividend status. Boxplots compare the two groups using a logarithmic y-axis. The non-dividend group has a higher median and several especially large outliers.

![P/E boxplots by dividend status](figures/q2_pe_boxplot.png)

**Figure 2.** Distribution of log(P/E) by dividend status. The histograms show the distributions after taking the natural log of P/E, which makes the wide range of values easier to view. The bars are company counts, and the dividend-paying group has many more companies.

![Histogram of log P/E by dividend status](figures/q2_log_pe_histogram.png)

<details>
<summary>Full command-line output from Q2</summary>

```text
Q2: Dividend status compared with P/E ratio
Total companies in CSV: 503
Companies used after filtering: 458
Companies removed (missing data or P/E <= 0): 45

                            Pays dividend    No dividend
Number of companies:                 380             78
Mean P/E:                         28.928        124.077
Median P/E:                       22.473         27.190
Standard deviation:               34.522        610.315
IQR:                              15.485         27.317

Mean difference (payers - nonpayers): -95.149
Welch t-test: t = -1.3764, p = 0.172672
Mann-Whitney: U = 11901.000, p = 0.00612574
Welch t-test on log(P/E): t = -2.6974, p = 0.00840847
Cohen's d = -0.376
Rank-biserial correlation = -0.197

Conclusions (alpha = 0.05):
Welch t-test: Fail to reject H0; no significant difference in mean P/E.
Mann-Whitney: Reject H0; Non-dividend payers tend to have higher P/E ratios.
Welch t-test on log(P/E): Reject H0; mean log(P/E) differs between groups.
Note: Both outlier-resistant methods (Mann-Whitney and the log-scale t-test) find a significant difference. The raw t-test does not, because a few extreme P/E values inflate the standard deviation of the non-dividend group.

Saved figures/q2_pe_boxplot.png
Saved figures/q2_log_pe_histogram.png
```

</details>

### Q3: How does company size relate to proximity to the 52-week stock-price high?

Out of 503 companies, 486 had a usable price, 52-week high, and market cap; 17 were removed for missing data. We split the companies at the median market cap of **$40.30 billion**, which gives two halves of 243 companies each.

| Measurement | Larger half | Smaller half |
|---|---|---|
| Number of companies | 243 | 243 |
| Mean % of 52-week high | 85.47 | 79.83 |
| Median % of 52-week high | 88.59 | 84.42 |
| Standard deviation | 11.70 | 15.76 |
| IQR | 14.59 | 19.81 |

For both group tests, the null hypothesis was that the larger and smaller halves trade equally close to their 52-week highs. The alternative was that they differ.

- **Welch t-test:** t = 4.4809, p = 9.5 × 10⁻⁶. We reject the null hypothesis. On average, larger companies trade **5.64 percentage points** closer to their 52-week highs.
- **Mann–Whitney U test:** U = 36171, p = 1.8 × 10⁻⁵. We reject the null hypothesis. Larger companies tend to trade closer to their highs.
- **Effect sizes:** Cohen's d = 0.407 and rank-biserial correlation = 0.225, both positive, meaning the larger half trades closer to its highs. Both indicate a small-to-moderate effect. Unlike in Q2, the two groups have similar spreads and no huge outliers, so Cohen's d is reasonable to use here.
- **Spearman correlation (all 486 companies, no split):** ρ = 0.217, p = 1.4 × 10⁻⁶. There is a significant positive relationship between market cap and % of 52-week high, but it is weak. Company size explains only a small part of how close a stock is to its high.

All three methods agree. The smaller half also has more spread (standard deviation 15.76 versus 11.70). Smaller companies are more likely to be far below their highs: every company trading below 40% of its high is in the smaller half.

**Robustness check:** Paramount Global (0.7% of its high) is almost certainly a data error. Removing it changes the Welch t-test to t = 4.36, p = 1.6 × 10⁻⁵, and the smaller half's mean to 80.15%, so the conclusion does not change.

**Figure 3.** Proximity to the 52-week high by company size. The larger half has a higher median and a narrower box. The two lowest points in the smaller half are Paramount Global and FMC Corporation.

![Boxplots of percent of 52-week high by size](figures/q3_pct_high_boxplot.png)

**Figure 4.** Company size vs. proximity to the 52-week high for every company, with market cap on a log scale. The dashed line marks the median used for the split. The upward trend is visible, but the scatter is wide at every size.

![Scatter of market cap vs percent of 52-week high](figures/q3_size_scatter.png)

<details>
<summary>Full command-line output from Q3</summary>

```text
Q3: Company size compared with proximity to the 52-week high
Total companies in CSV: 503
Companies used after filtering: 486
Companies removed (missing price, 52-week high, or market cap): 17
Median market cap used for the split: $40.30 billion

                            Larger half    Smaller half
Number of companies:                243             243
Mean % of 52-week high:           85.47           79.83
Median % of 52-week high:         88.59           84.42
Standard deviation:               11.70           15.76
IQR:                              14.59           19.81

Mean difference (larger - smaller): 5.64 percentage points
Welch t-test: t = 4.4809, p = 9.45506e-06
Mann-Whitney: U = 36171.0, p = 1.76123e-05
Cohen's d = 0.407
Rank-biserial correlation = 0.225
Spearman rho (all companies) = 0.217, p = 1.41385e-06

Five companies furthest below their 52-week high:
  PARA   Paramount Global               price $3.36, high $466.00, 0.7% of high
  FMC    FMC Corporation                price $4.47, high $30.54, 14.6% of high
  ENPH   Enphase Energy                 price $24.99, high $73.74, 33.9% of high
  FICO   Fair Isaac                     price $698.18, high $1858.91, 37.6% of high
  CSGP   CoStar Group                   price $27.54, high $72.50, 38.0% of high

Conclusions (alpha = 0.05):
Welch t-test: Reject H0; Larger companies trade closer to their highs on average.
Mann-Whitney: Reject H0; Larger companies tend to trade closer to their highs.
Spearman: Significant positive monotonic relationship between size and % of high.

Saved figures/q3_pct_high_boxplot.png
Saved figures/q3_size_scatter.png
```

</details>

### Q4: How does earnings per share relate to current share price?

Out of 503 companies, 486 had both EPS and price; 17 were removed for missing data. We **kept the 28 companies with negative EPS**, as planned, so companies that reported losses are included.

**Fit 1: all 486 companies**

| Measurement | Value |
|---|---|
| Fitted line | Price = 16.082 × EPS + 78.128 |
| R² | 0.8106 |
| Pearson r | 0.9004 (p = 5.1 × 10⁻¹⁷⁷) |
| Spearman ρ | 0.7838 (p = 3.3 × 10⁻¹⁰²) |

For both correlations, the null hypothesis was that there is no relationship between EPS and price. We reject it. Higher EPS goes with a higher share price, and the Spearman test confirms this without assuming a straight line.

**Influence check.** Using the rule-of-thumb cutoff of Cook's distance > 4/n = 0.0082, **25 companies** were flagged as influential. The five most influential:

| Company | EPS (USD) | Price (USD) | Cook's distance |
|---|---|---|---|
| AutoZone (AZO) | 152.55 | 3,156.76 | 1.057 |
| NVR, Inc. (NVR) | 360.93 | 5,792.63 | 0.757 |
| Paramount Global (PARA) | −65.54 | 3.36 | 0.630 |
| Mettler Toledo (MTD) | 44.37 | 1,698.47 | 0.142 |
| Allstate (ALL) | 49.98 | 250.20 | 0.087 |

**Fit 2: without the 25 influential companies (n = 461)**

| Measurement | All companies | Without influential | Change |
|---|---|---|---|
| Slope | 16.082 | 16.706 | +4% |
| Intercept | 78.128 | 61.309 | |
| R² | 0.8106 | 0.5747 | drops by 0.24 |
| Pearson r | 0.9004 | 0.7581 | |
| Spearman ρ | 0.7838 | 0.7728 | almost unchanged |

The **slope barely changes**, but **R² drops from 0.81 to 0.57**. A handful of companies with very high share prices sit far out along the line. They make the fit look much stronger than it is for a typical S&P 500 company. Spearman ρ, which uses ranks and is not affected by extreme values, stays about 0.78 either way, which supports this reading.

**Connection to Q2.** Because Price = P/E × EPS, the slope acts like a "typical" P/E. The fitted slope (about 16) is lower than the median P/E of profitable companies (23.39). NVR has the largest EPS by far, and its own P/E is 16.05, almost exactly the slope of Fit 1. Points far out along the x-axis have the most pull on a least-squares line, so NVR effectively sets the slope.

**Figure 5.** Share price vs. EPS with the fitted line. The five most influential companies are labeled.

![Scatter of EPS vs price with fitted line](figures/q4_eps_price_fit.png)

**Figure 6.** Residuals (actual − predicted price) vs. EPS. The residuals fan out as EPS increases, so the line's errors get larger for higher-earning companies. This is what we would expect if price is roughly EPS multiplied by a P/E that varies from company to company.

![Residual plot](figures/q4_residuals.png)

**Figure 7.** The fit with and without the influential companies (red, left). Note the different axis ranges: without the influential companies, the scatter around the line is much easier to see.

![Fit comparison with and without influential points](figures/q4_fit_comparison.png)

<details>
<summary>Full command-line output from Q4</summary>

```text
Q4: Earnings per share compared with share price
Total companies in CSV: 503
Companies used after filtering: 486
Companies removed (missing EPS or price): 17
Companies with negative EPS (kept): 28

Fit 1: all companies
  Price = 16.082 x EPS + 78.128
  R^2 = 0.8106
  Pearson r = 0.9004, p = 5.08151e-177
  Spearman rho = 0.7838, p = 3.25161e-102
  Median P/E of profitable companies (for comparison): 23.39

Influence check: Cook's distance threshold 4/n = 0.0082
Influential companies (D > threshold): 25
Five most influential companies:
  AZO    AutoZone                     EPS   152.55, price $ 3156.76, Cook's D = 1.057
  NVR    NVR, Inc.                    EPS   360.93, price $ 5792.63, Cook's D = 0.757
  PARA   Paramount Global             EPS   -65.54, price $    3.36, Cook's D = 0.630
  MTD    Mettler Toledo               EPS    44.37, price $ 1698.47, Cook's D = 0.142
  ALL    Allstate                     EPS    49.98, price $  250.20, Cook's D = 0.087

Fit 2: without the 25 influential companies (n = 461)
  Price = 16.706 x EPS + 61.309
  R^2 = 0.5747
  Pearson r = 0.7581, p = 2.9428e-87
  Spearman rho = 0.7728, p = 1.11956e-92

Change in slope: 16.082 -> 16.706
Change in R^2:   0.8106 -> 0.5747

Conclusions (alpha = 0.05):
Pearson: Reject H0; EPS and price have a significant linear relationship (EPS explains 81.1% of the variation in price).
Spearman: Reject H0; higher EPS goes with higher price even without assuming a straight line.
Sensitivity: without influential companies, EPS explains 57.5% of the variation in price.

Saved figures/q4_eps_price_fit.png
Saved figures/q4_residuals.png
Saved figures/q4_fit_comparison.png
```

</details>

---

## Conclusions

### Q2: Dividends and P/E

- **What we found:** Among profitable S&P 500 companies, non-dividend payers tend to have higher P/E ratios than dividend payers (median 27.2 vs. 22.5; Mann–Whitney p = 0.006; log-scale Welch t-test p = 0.008).
- **Did we find what we expected?** Yes. Our proposal predicted that dividend payers "may have somewhat lower P/E ratios," and that is what we found. The effect is small (rank-biserial correlation = −0.197).
- **Is there a clear conclusion?** **Yes**, with a caveat. The two outlier-resistant tests agree that the groups differ. The raw Welch t-test does not (p = 0.173), because a few extreme P/E values in the non-dividend group inflate its mean and standard deviation. We trust the outlier-resistant methods here because the P/E data is so heavily skewed.
- **What we can't say:** This does not show that paying a dividend causes a lower valuation. Industry sector may explain part of the relationship: growth-focused companies, such as many tech firms, often skip dividends and tend to have higher P/E ratios. Comparing payers and non-payers *within* each sector would test this, since the dataset includes a Sector column.

### Q3: Company size and the 52-week high

- **What we found:** Larger companies trade closer to their 52-week highs than smaller ones (mean 85.5% vs. 79.8% of their highs; Welch p ≈ 0.00001; Mann–Whitney p ≈ 0.00002). The relationship also holds across all companies without the split (Spearman ρ = 0.22, p ≈ 0.000001).
- **Did we find what we expected?** Yes. Our proposal suspected that "larger firms may trade slightly closer to their highs, but the difference could be small." The difference is statistically clear but modest: about 5.6 percentage points, a small-to-moderate effect (Cohen's d = 0.41).
- **Is there a clear conclusion?** **Yes.** All three methods agree, and the result holds when the Paramount data error is removed. Smaller companies were also more spread out, and every stock trading below 40% of its high was in the smaller half.
- **What we can't say:** Size explains only a small part of the variation (ρ = 0.22). Because the data is one snapshot, we can't tell whether large companies *always* hold up better or whether the year covered by this data happened to favor them. Snapshots from several different dates would answer that, and adding sector or a volatility measure would help explain why.

### Q4: Earnings per share and share price

- **What we found:** There is a strong, significant positive relationship between EPS and share price (Price ≈ 16.1 × EPS + 78; R² = 0.81; Spearman ρ = 0.78).
- **Did we find what we expected?** Mostly. We expected a positive association weakened by valuation differences and extreme values. What surprised us was *how much* a few companies mattered. Removing the 25 influential companies left the slope almost unchanged (16.1 → 16.7) but dropped R² from 0.81 to 0.57. For a typical company, EPS explains closer to 57% of the variation in price, not 81%.
- **Is there a clear conclusion?** **Yes:** companies with higher earnings per share have higher share prices, and the slope of about 16 is stable. The full-data R² overstates how well EPS predicts price, because a few very high-priced stocks (NVR, AutoZone, Mettler Toledo) dominate the fit.
- **What we can't say, and what would help:** The fanning residuals show that a straight line with constant error is not the best model. Price is closer to *proportional* to EPS, with a P/E multiple that varies by company. Two better next steps would be to fit log(Price) against log(EPS) for profitable companies, or to model P/E directly, which ties back to Q2. A simple line can't explain why one company's P/E is higher than another's; that would need data on expected growth, industry, or risk.

### Overall

All three questions produced a clear, statistically significant answer, and each matched the direction we predicted in the proposal. The bigger lesson was about *how* to answer them. In every question, a few extreme or incorrect values (very high P/E ratios in Q2, a corrupted Paramount row in Q3, a handful of very high-priced stocks in Q4) could have changed or overstated the conclusion. Using outlier-resistant methods (Mann–Whitney, log transforms, Spearman correlation, and Cook's distance) alongside the standard tests is what let us trust the results. Because the data is a single snapshot, these are associations at one point in time, not causes, and they are not investment advice.

---

## Individual Reflections

Each team member answered these questions individually:

1. How do you feel about the process? What surprised you along the way? What did you learn about the questions asked, the data, and this approach to answering those questions? If you had to do it again, what would you do differently?
2. Reflect on your growth this semester. Do you feel better about your skills? Have your study and work habits improved (or not)? What feedback do you have for the instructors on this assignment and the lectures, labs, and assignments that prepared you for it?

### Aden Pierce

Aden Pierce

I enjoyed this project because we were able to take what we learned throughout the semester and apply it to something that I actually find interesting outside of engineering. What surprised me most was how much a few outliers could affect our results. Going into the project, I expected some of the relationships between company financials and stock prices to be more straightforward than they actually were. I learned that just because a statistical test gives you a result does not necessarily mean it tells the whole story. It is important to understand the data, recognize its limitations, and consider different ways of analyzing it. If I were to do this project again, I would spend more time exploring the dataset beforehand and potentially use data from multiple years to see how consistent our findings are.

Looking back on this semester, I definitely feel more confident in my ability to use Python and approach problems that I may not immediately know how to solve. I think I have improved at troubleshooting and breaking down more complicated problems, although my time management could still use some improvement. The lectures, labs, and assignments helped build a foundation that we were able to apply throughout this project. I also appreciated having the freedom to choose a topic that interested us because it made the assignment feel more meaningful. One suggestion I would have is to incorporate smaller, open-ended assignments throughout the semester that give students opportunities to apply what they have learned without necessarily having a step-by-step guide.


### Grant Tiller

Overall, I thought the process was pretty smooth. I like tackling one problem at a time, and breaking the project into separate questions made it much easier to handle all the data and everything we had to work through.

What surprised me was how important it was to run several different statistical tests on the same question, and how many kinds of tests there are. Before this project, I didn't realize that one test, like a t-test, can give a different answer than another test, like Mann–Whitney or a correlation, on the same data. Seeing that showed me why checking a result in more than one way matters.

From the questions we asked, I learned that all three of our topics showed a statistically significant relationship. It was interesting that every variable we picked had a clear effect in our analysis, even though some of the effects were smaller than others.

About the data itself, I learned that a few outliers can skew the results so much that they could have ruined the project. A handful of companies with extreme or unusual values had a huge effect on our results, so looking at what happens with and without those companies turned out to be really important. Sometimes taking out companies with clear outliers or something unusual going on gives a better picture of the overall trend.

From this approach, I realized that automating the analysis makes it much easier to digest a large amount of data at once, and that Python gives you a lot of ways to find your own answers instead of relying on someone else's.

If I did this project again, I would use data from multiple points in time instead of a single snapshot. I would also write the code so you could feed in any dataset and it would run the same analysis. That way, we could compare different time periods and see whether our results were a one-time thing in this dataset or an actual trend.

Looking back at how far I've come since the start of the course and the start of this project, I feel a lot more confident in my engineering skills and in my ability to solve problems with Python.

I feel better about my coding skills and my problem-solving skills, especially in how I approach a new problem: how to look at it, break it down, and figure out where to start.

I think my study and work habits have improved this semester, mostly because of the amount of work I had to do. As my classes get harder the deeper I get into engineering, I've had to be more proactive, put more time into learning the material, and actually follow a plan instead of just studying a little here and there.

For feedback on this assignment, I thought it was very interesting, and being able to choose a topic we were actually interested in made it a lot better. I enjoyed that part a lot. 

As for the lectures, labs, and assignments, I think the assignments built on each other and gave us the tools we needed to complete a project like this, and the lectures helped us understand what those tools do and how to use them. Overall, I think it all worked well together. One suggestion is that more code-heavy lectures, or more problem solving in Python instead of hypothetical examples, could be useful.

### Sawyer Dole

I enjoyed this project because it gave us the opportunity to apply what we learned throughout the semester to a topic outside of engineering that is relevant to our lives. One thing that surprised me was how much a few outliers could influence the results of our statistical tests. This was especially apparent when comparing earnings per share to stock price, where removing influential data points significantly changed our R² value. I learned the importance of cleaning data, using multiple statistical methods, and understanding the limitations of a dataset before drawing conclusions. If I were to do this project again, I would spend more time exploring the dataset before beginning the analysis and potentially use historical data to see if our conclusions hold true over time.

Throughout this semester, I have become more comfortable using Python to analyze data and solve problems. This project helped bring together many of the concepts we learned individually throughout the lectures, labs, and assignments. I think my approach to problem-solving has improved, especially when it comes to breaking down larger problems into smaller steps and troubleshooting code. One area I could improve on is starting assignments earlier to give myself more time to work through issues. I liked having the freedom to choose a dataset that interested us for the final project. I think incorporating more open-ended, real-world examples into the labs throughout the semester would help students prepare for this type of assignment.

---

## Presentation and Demo

- **Presentation slides:** [docs/ENGR315_Group30_Presentation.pdf](docs/ENGR315_Group30_Presentation.pdf)
- **Project proposal:** [docs/ENGR315_Group30_Project_Proposal.pdf](docs/ENGR315_Group30_Project_Proposal.pdf)
- **Live demo:** we walk through this repo and run `run_all.py`, which answers all three questions. The demo recording (MP4) is submitted on Canvas.

---

## Actions That Need to Be Completed

A checklist for anyone who wants to reproduce this project, with the issues our group ran into at each step.

- [x] **Choose a dataset and questions.** We picked five candidate questions and kept three. Q5 (interest rates vs. five-year returns) was dropped because the dataset has no historical data, and Q1 (EBITDA vs. market cap) was replaced by Q4 in the final proposal.
- [x] **Download the dataset into `data/`.** *Issue:* downloading the CSV several times produced a file named `constituents-financials (3).csv`; we renamed it so the code could find it.
- [x] **Set up the GitHub repo and add all team members as collaborators.** *Issue:* the plots folder was first named `graphs/`, which broke the image links in the README until we renamed it `figures/`. Several of us editing at once also led to merge commits, so we learned to pull before pushing.
- [x] **Write and run the Q2 script.** *Issue:* the raw Welch t-test disagreed with the Mann–Whitney test, which led us to add a log(P/E) robustness check.
- [x] **Write and run the Q3 script.** *Issue:* found the Paramount Global data error; we checked that it does not affect the conclusion.
- [x] **Write and run the Q4 script.** *Issue:* the planned `statsmodels` dependency was replaced by computing Cook's distance with NumPy, checked against `statsmodels`.
- [x] **Write results and conclusions for all three questions.**
- [ ] **Each team member writes an individual reflection.**
- [ ] **Add the presentation PDF to `docs/`.**
- [ ] **Present in class and record the demo (MP4).**
- [ ] **Submit the presentation and demo, and the repo URL, on Canvas.**

---

## References / Source Files

[1] DataHub, "S&P 500 Companies with Financial Information," dataset and documentation, https://datahub.io/core/s-and-p-500-companies-financials (accessed Oct. 22, 2026).

[2] SciPy documentation, `scipy.stats`, https://docs.scipy.org/doc/scipy/reference/stats.html

[3] pandas documentation, https://pandas.pydata.org/docs/

[4] Matplotlib documentation, https://matplotlib.org/stable/

[5] NumPy documentation, https://numpy.org/doc/stable/

[6] statsmodels documentation (used to check our Cook's distance calculation), https://www.statsmodels.org/stable/

[7] R. D. Cook, "Detection of Influential Observation in Linear Regression," *Technometrics*, vol. 19, no. 1, pp. 15–18, 1977.
