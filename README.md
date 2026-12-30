# Fiscal Policy PBL Simulator 2.0 — a classroom tool

English | [한국어](README.ko.md)

An interactive general-equilibrium model for teaching public economics.
Students choose how a government taxes and what it spends on, then see the
effects on output, hours, capital, tax rates, inequality and welfare, both in
the long run and year by year along the transition.

**Open the app:** [English](https://profguclass.github.io/Fiscal-Policy-Simulator/) | [한국어](https://profguclass.github.io/Fiscal-Policy-Simulator/?lang=ko)

## What students can change

| Sidebar item | Setting |
|---|---|
| A | Public expenditures: total government spending, G/Y, before any change (A1), and its composition across public investment, in-kind transfer and cash transfer (A2); the share of the cash transfer paid to middle-income households, g (A3) |
| B | Tax mix: the shares of revenue from the labor, capital and consumption taxes, and the middle- and low-income households' labor-tax rates as percentages h (B2) and hᴸ (B3) of the high-income rate |
| C | Change in G/Y: by how many percentage points (C1), so the current economy has G/Y = A1 + C1; whether the change is permanent or temporary, and for how many years (C2); how the change splits across public investment, in-kind transfer and cash transfer, in percentage points (C3); which taxes finance the change, in percentage points (C4; left at zero, like B1) |
| D | Exogenous parameters: how much households value in-kind transfer, φ (D1); shares of middle- and low-income households, λᴹ (D2a) and λᴸ (D2b), so the high-income share is λᴴ = 1 − λᴹ − λᴸ; the middle-income share of private capital, k (D3); public-capital productivity, θ_G (D4); a minimum wage in the low-income labor market, none or 50–150% of the default benchmark's competitive low-income wage (D5); the number of employers setting the low-income wage, n (D6, in **⚙ Benchmark** only); and the consumption habit of high-income households, η, 0–0.7 (D7) |

Items A–C are fiscal policy. Items D1–D4 are exogenous parameters, features of the
economy rather than policy choices, grouped in their own box in the sidebar. The same box
holds the minimum wage (D5), shows the number of employers (D6) and holds the consumption
habit (D7). All three are off by default: no minimum wage, a competitive market (n = ∞)
and no habit (η = 0).

The benchmark economy is calibrated to Korea-like data: GDP ₩3,000 trillion and
government spending ₩900 trillion (G/Y = 30%), split 20/60/20 across public investment,
in-kind transfer and cash transfer, with revenue 50% from the labor tax, 30% from the
capital tax and 20% from the consumption tax; C/Y = 50%; household shares
λᴴ/λᴹ/λᴸ = 0.2/0.5/0.3; middle-income households own k = 30% of private capital and receive g = 20% of the cash
transfer; low-income households pay hᴸ = 20% of the high-income labor-tax rate;
θ_G = 0.10, φ = 0.50 and h = 50%. Users can replace this
benchmark with their own (**⚙ Benchmark**). Levels are shown in ₩ trillion; per-person
amounts and wages in ₩ million per person, for a population of 51.7 million.

Sidebar changes take effect when you click **▶ Run**, so several settings can be
changed before the model is solved again. **↺ Reset** returns the sidebar to the
benchmark.

## What the app shows

S1 and S2 compare two economies: **(A) the benchmark** and **(B) the economy
under the sidebar's current settings**, with G/Y = A1 + C1. S3 changes only government spending, in
both, and compares the multipliers.

- **S1. Comparison between Old and New Equilibrium:** a table of the two
  steady states, (A), (B) and the % change, with every variable numbered and
  grouped by category: commodity market, capital market (including the real
  interest rate and the rental rate of capital), labor market (hours, wage,
  each type's wage, labor productivity), government expenditure, government
  revenue, each of the three household types' consumption and hours (per
  person and group total), household income (labor, capital, market and
  disposable income), inequality (three-group Ginis of market and disposable
  income, income and consumption ratios, the skill premium wᴴ/wᴹ and the
  primary-secondary wage gap wᴹ/wᴸ) and welfare. Each welfare index (A = 100) has two values: the **new equilibrium**
  and the value **accumulated** over the move from the old to the new
  equilibrium. When D5 or D6 is in use, four rows on the low-income labor market follow
  (64–67): the employment rate, the unemployment rate, the wage markdown wᴸ/MPLᴸ and the
  employers' profit π. A bar chart shows the % changes. If the change in C is
  temporary (C2), (B) is the equilibrium the economy ends at, with G/Y back at
  A1.
- **S2. Transition from Old to New Equilibrium:** the year-by-year path from
  (A) to (B), with one tab per S1 category and every chart in S1's units. In
  each chart a dotted line marks the benchmark level and a dashed line the new
  equilibrium. The Welfare tab shows each year's welfare and the welfare
  accumulated up to that year.
- **S3. Multiplier Effect of Government Spending:** changes G/Y by item C
  (a rise or a cut, split as in C3, financed as in C4, permanent or temporary per C2) in both (A)
  and the current settings at G/Y = A1,
  holding everything else fixed. For S1's variables except inequality and welfare, it reports the
  multipliers ΔX/ΔG, the change in X per dollar of the change in spending,
  long-run and on impact (year 0): (A)'s LR and Year0 in the benchmark, (B)'s LR
  and Year0 in the current settings, and the differences (B)-(A) in LR ME and
  (B)-(A) in Year0 ME.
  Bar charts compare them.

An Appendix, opened in a separate window, tells the model agent by agent, first
in words and then with the equations in boxes. It opens in the main page's language,
and the **🌐 한국어로 보기 / 🌐 View in English** button under its title switches
between English and Korean:

| Section | Contents |
|---|---|
| A.1 | The cast, the symbols, and how to read the Greek letters |
| A.2 | Firms: production, the CES primary labor market, wages and the rental rate |
| A.3 | High-income households: utility, budget, first-order conditions, Euler equation |
| A.4 | Middle- and low-income households: budgets and the hours rule |
| A.5 | Government: spending, public capital and the four taxes |
| A.6 | Market clearing: adding up the households and the goods market |
| A.7 | Steady state, calibration targets, why δ = 10%, the transition |
| A.8 | Every number in the default benchmark, with its panel item and source |
| A.9 | How the app solves the model: steady state, which economies are compared, the saddle path |
| A.10 | What the app reports: incomes, ratios, the Gini, welfare and multipliers |
| A.11 | Minimum wage and employers' wage-setting (items D5, D6) |
| A.12 | Consumption habit (item D7): what it is, its economic implications, the equations |

## The model, briefly

- **Households.** Three types. High-income households (λᴴ) own the share 1 − k of
  the capital, decide all saving, and pay the capital tax and the labor tax τⁿ.
  Middle-income households (λᴹ) hold the share k passively, receive its net payout
  (after-tax rent less their share of investment), spend all their income each year,
  and pay the capital tax and the labor tax h·τⁿ (h = 50% by default, item B). Low-income households (λᴸ) also spend all their
  income, pay the labor tax hᴸ·τⁿ (hᴸ = 20% by default), and receive the cash transfer
  not paid to middle-income households (who get the share g = 20% by default). Everyone pays the
  consumption and lump-sum taxes. Utility is `ln(C + φ·Gᶜ) + θ_L·ln(1 − N)`.
- **Production.** `Y = Ā·K^θK·(Kᴳ/K̄ᴳ)^θG·N₁^θ₁·N₂^θ₂`, with θK + θ₁ + θ₂ = 1.
  High- and middle-income households work in the primary labor market N₁, a CES
  blend of the two skill types (elasticity of substitution σ = 1.4); low-income
  households work in the separate secondary market N₂. By default each type earns its own
  marginal product. Public capital raises productivity when θ_G > 0.
- **Low-income labor market (optional, D5 and D6).** With n < ∞ employers (Cournot), the
  low-income wage is set below the marginal product, and the employers' profit goes to the
  owners of capital and is taxed at τᵏ. A minimum wage between the employers' wage and the
  competitive wage raises low-income hours and output. Above the competitive wage,
  employers hire less and some low-income households are unemployed; they live on the cash
  transfer, as there is no unemployment benefit.
- **Consumption habit (optional, D7).** With η > 0, high-income households value only the
  part of X = Cᴴ + φ·Gᶜ above η times last year's X, so they change consumption gradually.
  In a transition consumption jumps less at year 0 and investment more, while output still
  jumps. Long-run results do not depend on η.
- **Government.** The four taxes together raise revenue equal to total spending
  every year, each a fixed share of it, so their rates adjust year by year. The
  capital tax falls on rental income from capital and distorts saving. The labor tax
  falls on wages and distorts work. The consumption tax distorts work only, as long as
  its rate stays constant over time.
- **Spending.** Public investment accumulates into public capital. In-kind transfer
  uses up output and is valued by households through φ. Cash transfer only moves
  income to households.
- **Solution.** Steady states are solved exactly by Newton's method, to about 13
  decimal places; if none exists (a tax rate would have to reach 100%, or a household
  would have nothing to consume), the app says so and explains why. Transition paths
  come from log-linearizing around the destination steady state, numerically, and
  solving the saddle path by eigen-decomposition (Blanchard–Kahn): private capital
  is the state (plus last year's high-income consumption when D7 is used), high-income
  consumption the forward-looking choice, and the three parts of spending the forcing. A temporary change applies to G/Y only; every other
  setting is permanent. If the path cannot be computed at extreme tax rates, the
  steady-state comparisons and long-run multipliers are still shown.
- **Incomes, inequality and welfare.** Each year's levels come from solving the
  static equations exactly along the path. Market income is labor plus capital
  income before taxes and transfers; disposable income is the right-hand side of each
  budget. The Gini is computed over the three groups (four when a minimum wage causes
  unemployment, with the unemployed as their own group),
  Σᵢ Σⱼ λⁱλʲ |yⁱ − yʲ| / (2ȳ), so it ignores inequality within each group and runs
  below survey Ginis. Welfare is measured as a consumption-equivalent index
  (benchmark = 100), valued with the current φ: the permanent % change in benchmark
  consumption, hours unchanged, that gives the same utility.
  Accumulated welfare is discounted with β = 1/(1+r), adds up years 0 to 100 and
  counts year 100 for every year after that.

### Fixed and calibrated parameters

| Parameter | Value | Kind | Target or source |
|---|---|---|---|
| θ_N = θ₁ + θ₂ | 0.58 | Fixed | Korea's adjusted labor share |
| θ_K | 0.42 | Fixed | 1 − θ_N |
| σ | 1.4 | Fixed | Elasticity of substitution between H and M labor (Katz–Murphy) |
| δ | 0.10 | Fixed | Depreciation plus trend growth; gives (K + Kᴳ)/Y = 3.2 |
| θ_L | 1.231 | Calibrated | Hours N = 1/3 |
| θ₁, θ₂ | 0.520, 0.060 | Calibrated | wᴸ = ½·wᴹ |
| α | 0.497 | Calibrated | wᴹ = ½·wᴴ |
| r | 2.69% (β = 0.974) | Calibrated | C/Y = 50%, from r = δ(1 − τᵏ)θ_K/(I/Y) − δ with I/Y = 0.26 |
| Ā | 229.2 | Calibrated | GDP = ₩3,000 trillion |
| K̄ᴳ | ₩900 trillion | Calibrated | Half the benchmark's public capital |

Calibrated values are found once, in the default benchmark, and then held fixed for
every other setting, so a change on the panel shows up as a real change in hours,
wages and output instead of being undone by recalibration.

The resulting benchmark has private capital ₩7,800 trillion (2.6 × GDP), public
capital ₩1,800 trillion, private investment ₩780 trillion and consumption ₩1,500
trillion. The balancing tax rates are τᵏ = 21.4%, τⁿ = 39.2% (19.6% for middle- and
7.8% for low-income households) and τᶜ = 12.0%. Hours per person are 0.35, 0.38 and
0.25 for high-, middle- and low-income households.

## What's inside

| File | Purpose |
|---|---|
| `fiscal_model.py` | The economics: steady-state and transition-path solvers. No UI code. |
| `app.py` | The Streamlit front end: the sidebar controls and Sections S1–S3. |
| `appendix.py` | The Appendix, shown on its own page via `?view=appendix`. |
| `kgu_emblem.png` | The emblem shown on the page. |
| `build_stlite.py` | Packages the app into `docs/` for GitHub Pages. |
| `docs/` | The published site (generated; do not edit by hand). |

## The website

The app is published with GitHub Pages (Settings > Pages > main branch, `/docs`
folder). There is no server: GitHub only serves the files, and each student's
browser downloads a Python runtime
([stlite](https://github.com/whitphx/stlite)) and runs the app itself.

After changing `app.py`, `appendix.py` or `fiscal_model.py`, rebuild and preview:

```bash
python build_stlite.py
python -m http.server 8000 --directory docs
```

Then open `http://localhost:8000`, and commit and push `docs/` along with the
changed source files.
