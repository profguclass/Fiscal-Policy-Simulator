"""
Streamlit teaching app: an interactive neoclassical growth model with government
spending and productive public capital, for exploring how fiscal policy
parameters and the *size*, *composition*, and *financing* of government spending
shape the whole economy.

Runs in the browser via stlite: build the site with  python build_stlite.py
"""

from dataclasses import replace
from pathlib import Path
from types import SimpleNamespace

import numpy as np
import pandas as pd
import plotly.graph_objects as go
import streamlit as st
import streamlit.components.v1 as components
from plotly.subplots import make_subplots

import appendix
from fiscal_model import (
    calibrate,
    consumption_equivalent,
    gini_of,
    habit_start,
    household_outcomes,
    period_welfare_gains,
    run_experiment,
    simulate_transition,
    steady_state_for_policy,
    type_utility,
    welfare_gains,
    SIGMA,
    WELFARE_LAST_YEAR,
)

# Language: English or 한국어, chosen at the top of the Control Panel. The choice is
# also kept in the URL (?lang=ko), so a reload and the Appendix window keep it.
LANGS = {"en": "English", "ko": "한국어"}
if "lang" not in st.session_state:
    st.session_state["lang"] = "ko" if st.query_params.get("lang") == "ko" else "en"
KO = st.session_state["lang"] == "ko"


def L(en, ko):
    """The text in the language chosen at the top of the Control Panel."""
    return ko if KO else en


st.set_page_config(page_title=L("Fiscal Policy PBL Simulator 2.0", "재정정책 PBL 시뮬레이터 2.0"),
                    page_icon="\U0001F3DB️", layout="wide")

# The Appendix window (opened by the button at the bottom of the page) runs this
# same app with ?view=appendix and shows only the Appendix.
if st.query_params.get("view") == "appendix":
    appendix.render(KO)
    st.stop()

# --------------------------------------------------------------------------
# Shared helpers for the tables and charts below.
# --------------------------------------------------------------------------


def focus_range(arrays):
    """A y-axis range hugging the plotted values (with a small margin), so the
    lines fill the chart instead of being squeezed against a zero line."""
    vals = np.concatenate([np.asarray(a, dtype=float).ravel() for a in arrays])
    vals = vals[np.isfinite(vals)]
    if vals.size == 0:
        return None
    lo, hi = vals.min(), vals.max()
    pad = 0.08 * (hi - lo) if hi > lo else max(0.05 * abs(lo), 0.05)
    return [lo - pad, hi + pad]


def level_panels(series_specs, yrs, cols=2):
    """One small panel per series (name, path of levels, color, benchmark level),
    each with its own y-axis, since levels come in different units, `cols` panels to a
    row. A dotted gray line marks the benchmark level and a dashed line the level the
    path settles at. Each panel is titled with its series, so there is no legend."""
    cols = min(cols, len(series_specs))
    rows = -(-len(series_specs) // cols)
    fig = make_subplots(rows=rows, cols=cols, subplot_titles=[spec[0] for spec in series_specs],
                        horizontal_spacing=0.12, vertical_spacing=0.32 / rows)
    for k, (name, levels, color, bench) in enumerate(series_specs):
        row, col = k // cols + 1, k % cols + 1
        shown = np.asarray(levels[:len(yrs)], dtype=float)
        hover = L("Year %{x}: %{y:,.4g}", "%{x}년 차: %{y:,.4g}")
        pct = None
        if abs(bench) > 1e-12:  # the hover also gives the % change from the benchmark level
            pct = (shown / bench - 1) * 100
            hover += L("<br>%{customdata:+.2f}% vs benchmark (", "<br>기준 경제 대비 %{customdata:+.2f}% (") \
                + f"{bench:,.4g})"
        fig.add_trace(go.Scatter(x=yrs, y=shown, mode="lines+markers", name=name,
                                  customdata=pct, hovertemplate=hover + "<extra></extra>",
                                  line=dict(color=color, width=2.5), marker=dict(size=4)),
                      row=row, col=col)
        fig.add_trace(go.Scatter(x=[yrs[0], yrs[-1]], y=[levels[-1], levels[-1]], mode="lines",
                                  name=f"{name}: {L('new equilibrium', '새 균형')}", hoverinfo="skip",
                                  line=dict(color=color, width=1.5, dash="dash")), row=row, col=col)
        fig.add_hline(y=bench, line_dash="dot", line_color="gray", row=row, col=col)
        rng = focus_range([levels[:len(yrs)], [levels[-1], bench]])
        if rng is not None and rng[1] - rng[0] < 1e-6 * max(1.0, abs(rng[0])):
            mid = (rng[0] + rng[1]) / 2  # a flat line (up to rounding): pad it like an exact one
            rng = [mid - max(0.05 * abs(mid), 0.05), mid + max(0.05 * abs(mid), 0.05)]
        fig.update_yaxes(range=rng, row=row, col=col)
    fig.update_xaxes(title_text=L("Years after the change", "변화 후 경과 연수"), row=rows)
    fig.update_annotations(font_size=12)  # long panel titles fit their half of the width
    fig.update_layout(height=270 * rows + 60, margin=dict(t=40, b=20), showlegend=False)
    return fig


def government_revenue(out):
    """Total tax revenue from `household_outcomes`: the capital tax on all rental income
    (owned by high- and middle-income households), the labor tax on high-income wages at τⁿ
    on middle-income wages at τⁿᴹ = h·τⁿ and on low-income wages at τⁿᴸ = hᴸ·τⁿ, the
    consumption tax on total consumption, and the lump-sum tax T from everyone (the
    population is 1)."""
    lam_H, lam_M, lam_L = out["shares"]
    C = lam_H * out["CH"] + lam_M * out["CM"] + lam_L * out["CL"]
    labor_tax = (out["tau_n"] * lam_H * out["labor_H"] + out["tau_nM"] * lam_M * out["labor_M"]
                 + out["tau_nL"] * lam_L * out["labor_L"])
    return out["tau_k"] * out["capital"] + labor_tax + out["tau_c"] * C + out["T"]


# Levels are in ₩ trillion: the benchmark's TFP is scaled so that its GDP is
# ₩3,000 trillion (see benchmark_calibration). Per-person amounts and wages are shown
# in ₩ million per person, dividing by the population.
POPULATION_MILLION = 51.7  # Korea's population, in millions
PP = 1.0 / POPULATION_MILLION  # ₩ trillion for the whole population -> ₩ million per person

# The three household types: key, label (with population share), color.
TYPE_INFO = (("H", L("High income", "고소득 가계"), "#0d9488"),
             ("M", L("Middle income", "중간소득 가계"), "#7c3aed"),
             ("L", L("Low income", "저소득 가계"), "#db2777"))
SUP = {"H": "ᴴ", "M": "ᴹ", "L": "ᴸ"}


def market_incomes(out):
    """Market income (before taxes and transfers) per person of each type: wages, plus
    capital income for high- and middle-income households, who own the capital."""
    return {"H": out["labor_H"] + out["capital_H"], "M": out["labor_M"] + out["capital_M"],
            "L": out["labor_L"]}


def equilibrium_rows(ss, out=None, inequality=True):
    """(category, variable, level) for every row of S1's table, from a steady state
    `ss` (or any object with the same fields) and its `household_outcomes` `out`.
    inequality=False leaves out Inequality."""
    if out is None:
        out = household_outcomes(ss, np.zeros((7, 1)))
    shares = dict(zip(("H", "M", "L"), ss.shares))
    cm, km, lm = (L("Commodity market", "생산물시장"), L("Capital market", "자본시장"),
                  L("Labor market", "노동시장"))
    ge, gr = L("Gov't expenditure", "정부지출"), L("Gov't revenue", "정부수입")
    TN, MN = L("₩ trillion", "조 원"), L("₩ million", "백만 원")
    WY = L("₩ million per full year of work", "백만 원, 1년 전부 일할 때")
    rows = [
        (cm, L(f"Output Y ({TN})", f"산출량 Y ({TN})"), ss.Y),
        (cm, L(f"Consumption C ({TN})", f"소비 C ({TN})"), ss.C),
        (cm, L(f"Investment I ({TN})", f"투자 I ({TN})"), ss.I),
        (km, L(f"Private capital K ({TN})", f"민간자본 K ({TN})"), ss.K),
        (km, L(f"Public capital Kᴳ ({TN})", f"공공자본 Kᴳ ({TN})"), ss.KG),
        (km, L("Real interest rate r (%)", "실질이자율 r (%)"), ss.r * 100),
        (km, L("Rental rate of capital R (%)", "자본 임대료율 R (%)"), ss.theta_K * ss.Y / ss.K * 100),
        (lm, L("Total Hours N (% of time)", "총노동시간 N (시간 대비 %)"), ss.N * 100),
        (lm, L(f"Average wage w ({WY})", f"평균 임금 w ({WY})"), ss.w * PP),
        (lm, L(f"  Wage, high income wᴴ ({WY})", f"  임금, 고소득 가계 wᴴ ({WY})"), ss.wH * PP),
        (lm, L(f"  Wage, middle income wᴹ ({WY})", f"  임금, 중간소득 가계 wᴹ ({WY})"), ss.wM * PP),
        (lm, L(f"  Wage, low income wᴸ ({WY})", f"  임금, 저소득 가계 wᴸ ({WY})"), ss.wL * PP),
        (lm, L(f"Labor productivity Y/N ({WY})", f"노동생산성 Y/N ({WY})"), ss.Y / ss.N * PP),
        (ge, L(f"Government spending G (total, {TN})", f"정부지출 G (합계, {TN})"), ss.G),
        (ge, L(f"  Public investment Iᴳ ({TN})", f"  공공투자 Iᴳ ({TN})"), ss.IG),
        (ge, L(f"  In-kind transfer Gᶜ ({TN})", f"  현물이전 Gᶜ ({TN})"), ss.GC),
        (ge, L(f"  Cash transfer Gᵀ ({TN})", f"  현금이전 Gᵀ ({TN})"), ss.GT),
        (gr, L(f"Government revenue (total, {TN})", f"정부수입 (합계, {TN})"),
         government_revenue(out)[0]),
        (gr, L("Capital-tax rate τᵏ (%)", "자본소득세율 τᵏ (%)"), ss.tau_k * 100),
        (gr, L("Labor-tax rate, high income τⁿ (%)", "노동소득세율, 고소득 가계 τⁿ (%)"), ss.tau_n * 100),
        (gr, L("Labor-tax rate, middle income τⁿᴹ = h·τⁿ (%)",
               "노동소득세율, 중간소득 가계 τⁿᴹ = h·τⁿ (%)"), ss.htm_share * ss.tau_n * 100),
        (gr, L("Labor-tax rate, low income τⁿᴸ = hᴸ·τⁿ (%)",
               "노동소득세율, 저소득 가계 τⁿᴸ = hᴸ·τⁿ (%)"), ss.htm_share_L * ss.tau_n * 100),
        (gr, L("Consumption-tax rate τᶜ (%)", "소비세율 τᶜ (%)"), ss.tau_c * 100),
        (gr, L(f"Lump-sum tax per person T ({MN})", f"1인당 정액세 T ({MN})"), out["T"][0] * PP),
    ]
    for i, name, _ in TYPE_INFO:
        cat = f"{name} (λ{SUP[i]} = {shares[i]:.2f})"
        C_i, N_i = getattr(ss, "C" + i), getattr(ss, "N" + i)
        rows += [
            (cat, L(f"Consumption C{SUP[i]} (per person, {MN})", f"소비 C{SUP[i]} (1인당, {MN})"), C_i * PP),
            (cat, L(f"Consumption λ{SUP[i]}·C{SUP[i]} (group total, {TN})",
                    f"소비 λ{SUP[i]}·C{SUP[i]} (집단 합계, {TN})"), shares[i] * C_i),
            (cat, L(f"Hours N{SUP[i]} (% of time, per person)", f"노동시간 N{SUP[i]} (시간 대비 %, 1인당)"),
             N_i * 100),
            (cat, L(f"Hours λ{SUP[i]}·N{SUP[i]} (% of time, group total)",
                    f"노동시간 λ{SUP[i]}·N{SUP[i]} (시간 대비 %, 집단 합계)"), shares[i] * N_i * 100),
        ]
    inc = L("Household's Income", "가계소득")
    m, y = market_incomes(out), {i: out["income_" + i] for i in ("H", "M", "L")}
    rows += [
        (inc, L(f"Labor income, total wN ({TN})", f"노동소득 합계 wN ({TN})"), out["labor"][0]),
        (inc, L(f"Labor income per high-income household wᴴNᴴ ({MN})",
                f"고소득 가계 1인당 노동소득 wᴴNᴴ ({MN})"), out["labor_H"][0] * PP),
        (inc, L(f"Labor income per middle-income household wᴹNᴹ ({MN})",
                f"중간소득 가계 1인당 노동소득 wᴹNᴹ ({MN})"), out["labor_M"][0] * PP),
        (inc, L(f"Labor income per low-income household wᴸNᴸ ({MN})",
                f"저소득 가계 1인당 노동소득 wᴸNᴸ ({MN})"), out["labor_L"][0] * PP),
        (inc, L(f"Capital income per high-income household RKᴴ ({MN})",
                f"고소득 가계 1인당 자본소득 RKᴴ ({MN})"), out["capital_H"][0] * PP),
        (inc, L(f"Capital income per middle-income household RKᴹ ({MN})",
                f"중간소득 가계 1인당 자본소득 RKᴹ ({MN})"), out["capital_M"][0] * PP),
        (inc, L(f"Market income per high-income household wᴴNᴴ + RKᴴ ({MN})",
                f"고소득 가계 1인당 시장소득 wᴴNᴴ + RKᴴ ({MN})"), m["H"][0] * PP),
        (inc, L(f"Market income per middle-income household wᴹNᴹ + RKᴹ ({MN})",
                f"중간소득 가계 1인당 시장소득 wᴹNᴹ + RKᴹ ({MN})"), m["M"][0] * PP),
        (inc, L(f"Disposable income per high-income household yᴴ ({MN})",
                f"고소득 가계 1인당 가처분소득 yᴴ ({MN})"), y["H"][0] * PP),
        (inc, L(f"Disposable income per middle-income household yᴹ ({MN})",
                f"중간소득 가계 1인당 가처분소득 yᴹ ({MN})"), y["M"][0] * PP),
        (inc, L(f"Disposable income per low-income household yᴸ ({MN})",
                f"저소득 가계 1인당 가처분소득 yᴸ ({MN})"), y["L"][0] * PP),
    ]
    q = L("Inequality", "불평등")
    rows += [] if not inequality else [
        (q, L("Gini coefficient of market income", "시장소득 지니계수"), gini_of(out, "market")[0]),
        (q, L("Gini coefficient of disposable income", "가처분소득 지니계수"),
         gini_of(out, "disposable")[0]),
        (q, L("Disposable income ratio yᴴ/yᴸ (per person)", "가처분소득 비율 yᴴ/yᴸ (1인당)"),
         y["H"][0] / y["L"][0]),
        (q, L("Disposable income ratio yᴹ/yᴸ (per person)", "가처분소득 비율 yᴹ/yᴸ (1인당)"),
         y["M"][0] / y["L"][0]),
        (q, L("Consumption ratio Cᴴ/Cᴸ (per person)", "소비 비율 Cᴴ/Cᴸ (1인당)"), ss.CH / ss.CL),
        (q, L("Consumption ratio Cᴹ/Cᴸ (per person)", "소비 비율 Cᴹ/Cᴸ (1인당)"), ss.CM / ss.CL),
        (q, L("Skill premium wᴴ/wᴹ", "숙련 프리미엄 wᴴ/wᴹ"), ss.wH / ss.wM),
        (q, L("Wage ratio wᴹ/wᴸ (primary vs secondary market)", "임금 비율 wᴹ/wᴸ (1차 대 2차 노동시장)"),
         ss.wM / ss.wL),
    ]
    return rows


def labor_market_rows(ss):
    """S1's rows for the low-income labor market (items D5 and D6), shown only when
    either is in use."""
    lm = L("Low-income labor market", "저소득 노동시장")
    TN = L("₩ trillion", "조 원")
    mpl = ss.theta_N2 * ss.Y / (ss.lam_L * ss.NL)
    return [
        (lm, L("Low-income employment rate (%)", "저소득 가계 고용률 (%)"), ss.e_L * 100),
        (lm, L("Low-income unemployment rate (%)", "저소득 가계 실업률 (%)"), (1.0 - ss.e_L) * 100),
        (lm, L("Low-income wage markdown wᴸ/MPLᴸ (%)", "저소득 가계 임금 마크다운 wᴸ/MPLᴸ (%)"),
         ss.wL / mpl * 100),
        (lm, L(f"Employers' profit from setting wages π ({TN})",
               f"고용주의 임금 결정 이윤 π ({TN})"), ss.pi if ss.pi > 1e-9 * ss.Y else 0.0),
    ]


def numbered(rows):
    """Variable names numbered 1, 2, ... in order, keeping the indent of G's parts:
    "  12. Public investment Iᴳ"."""
    return [f"{var[:len(var) - len(var.lstrip())]}{i}. {var.lstrip()}"
            for i, (_, var, _) in enumerate(rows, start=1)]


# TransitionPath fields and the SteadyState attribute each is a % deviation of.
PATH_FIELDS = (("Y", "Y"), ("C", "C"), ("I", "I"), ("K", "K"), ("KG", "KG"), ("N", "N"),
               ("W", "w"), ("WH", "wH"), ("WM", "wM"), ("WL", "wL"), ("CH", "CH"),
               ("CM", "CM"), ("CL", "CL"), ("NH", "NH"), ("NM", "NM"), ("NL", "NL"))


def regime_transition_path(ss_from, ss_to, ss_reverted=None, permanent=True,
                            duration_years=4, T_sim=200):
    """Perfect-foresight transition path for a switch from the structural regime/
    policy of ss_from to that of ss_to -- used for the "Cumulative Effects" panel's
    time series, where financing/composition/θ_G/household shares can all differ at
    once (not just G/Y, unlike the ΔG/Y-specific experiment). Financing, composition,
    θ_G and household shares are always treated as permanent, immediate switches, since
    this model has no mechanism for a structural parameter to "revert." Only total
    government spending G respects the sidebar's Duration control (item C2).

    If permanent, this linearizes around ss_to (the destination regime, already at
    its final G/Y, A1 + C1) with u_path=0 throughout -- G jumps to ss_to's share
    immediately and stays. If temporary, G instead falls back to item A1's share
    after duration_years -- but the economy does NOT return to ss_from itself
    (financing/composition/θ_G don't revert), so the true long-run anchor is a THIRD
    steady state, ss_reverted (required when permanent=False): ss_to's regime at
    G/Y = A1. Mirrors exactly how run_experiment's own temporary-shock case
    linearizes around ss_old (its analogous "reference/target" state) rather than
    ss_new, with g_path returning to exactly 0 (not a nonzero constant) after
    duration_years -- a nonzero forcing that never decays back to 0 breaks the
    saddle-path solver's implicit terminal condition and produces an explosive,
    non-converging path instead of a transition to a well-defined steady state."""
    ss_ref = ss_to if permanent else ss_reverted
    if not permanent and ss_reverted is None:
        raise ValueError("ss_reverted is required when permanent=False")

    k0 = np.log(ss_from.K / ss_ref.K)
    kg0 = np.log(ss_from.KG / ss_ref.KG) if (ss_from.KG > 0 and ss_ref.KG > 0) else 0.0
    if permanent:
        u_path = np.zeros((1, 3))
    else:
        # Each part of G moves by its own change (item C3), as a fraction of ss_ref's G.
        u_level = np.array([ss_to.IG - ss_ref.IG, ss_to.GC - ss_ref.GC,
                            ss_to.GT - ss_ref.GT]) / ss_ref.G
        u_path = np.vstack([np.tile(u_level, (duration_years, 1)), np.zeros((1, 3))])
    path = simulate_transition(ss_ref, u_path, k0=k0, kg0=kg0, T_sim=T_sim,
                               x0=habit_start(ss_from, ss_ref))

    # Re-express every path as a % deviation from ss_from; a level of 0 (hours at the
    # corner) has no % deviation, so such a path is shown as 0.
    for field, attr in PATH_FIELDS:
        X_ref, X_from = getattr(ss_ref, attr), getattr(ss_from, attr)
        if X_ref > 0 and X_from > 0:
            setattr(path, field, getattr(path, field) + 100.0 * np.log(X_ref / X_from))
        else:
            setattr(path, field, np.zeros_like(path.Y))
    if permanent:
        path.G = np.full_like(path.G, 100.0 * np.log(ss_to.G / ss_from.G))
    else:
        path.G = path.G + 100.0 * np.log(ss_ref.G / ss_from.G)
    return path

# --------------------------------------------------------------------------
# Sidebar -- model controls
# --------------------------------------------------------------------------

if "reset_version" not in st.session_state:
    st.session_state["reset_version"] = 0

def wkey(name: str) -> str:
    """Version every widget key with the reset counter, so clicking Reset forces
    Streamlit to fully remount each widget at its coded default -- merely deleting
    session_state and rerunning does not reliably redraw slider handles/labels
    client-side, even though the underlying computed value does reset correctly."""
    return f"{name}_{st.session_state['reset_version']}"


def dflt(name, default):
    """A widget's starting value: the value it had before the last language switch,
    if any, else its coded default (see switch_language)."""
    return st.session_state.get("carry", {}).get(name, default)


def switch_language():
    """Changing the language relabels every widget, and Streamlit treats a relabeled
    widget as a new one at its default. So the current sidebar values are carried
    over to the new widgets (through dflt), and the URL keeps the choice."""
    st.query_params["lang"] = st.session_state["lang"]
    tail = f"_{st.session_state['reset_version']}"
    st.session_state["carry"] = {k[:-len(tail)]: v for k, v in st.session_state.items()
                                 if isinstance(k, str) and k.endswith(tail)
                                 and not k.startswith("bench_")}
    st.session_state["reset_version"] += 1

# The default benchmark policy scenario (percentages, except θ_G, φ and the household
# shares λᴹ, λᴸ). Preferences and technology are always calibrated to it, so the same
# settings always describe the same economy, whatever benchmark a user compares against.
DEFAULT_BENCH = dict(f_N=50.0, f_K=30.0, f_C=20.0, f_L=0.0, theta_G=0.10, s_G=30.0,
                   f_IG=20.0, f_GC=60.0, f_GT=20.0, phi=0.50, lam_M=0.50, lam_L=0.30, htm=50.0,
                   kM=30.0, htmL=20.0, gtM=20.0)

# Fixed calibration, not sidebar controls: the labor share of income, the depreciation
# rate, and the default benchmark's targets -- hours worked, the wage gaps between the
# household types, GDP in ₩ trillion, and the consumption share C/Y.
theta_N = 0.58
delta_pct = 10.0
N_target_pct = 100.0 / 3.0  # one third of time
WAGE_M_TO_H = 0.5  # wᴹ = ½·wᴴ: the skill premium in the primary labor market
WAGE_L_TO_M = 0.5  # wᴸ = ½·wᴹ: the secondary labor market's wage
Y_TARGET = 3000.0  # GDP, ₩ trillion
C_Y_TARGET = 0.50  # C/Y
# The real interest rate that gives C/Y = 50% in the default benchmark. In a steady
# state I/Y = δ·(θ_K − f_K·G/Y)/(r + δ), and C/Y = 1 − I/Y − Iᴳ/Y − Gᶜ/Y.
_P = DEFAULT_BENCH
_I_Y = 1.0 - C_Y_TARGET - _P["s_G"] / 100.0 * (_P["f_IG"] + _P["f_GC"]) / 100.0
BENCH_r_pct = 100.0 * ((delta_pct / 100.0) * ((1.0 - theta_N) - _P["f_K"] / 100.0 * _P["s_G"] / 100.0)
                       / _I_Y - delta_pct / 100.0)
r_pct = BENCH_r_pct

# The benchmark in use: the sidebar's defaults (and Reset target), and the reference
# point Sections S1 and S2 compare the current settings against. A user can replace
# it for the rest of their session with "⚙ Benchmark".
bench = st.session_state.get("bench", DEFAULT_BENCH)
BENCH_f_K_pct, BENCH_f_N_pct, BENCH_f_C_pct = bench["f_K"], bench["f_N"], bench["f_C"]
BENCH_f_L_pct = bench["f_L"]
BENCH_theta_G = bench["theta_G"]
BENCH_s_G_pct = bench["s_G"]
BENCH_f_IG_pct, BENCH_f_GC_pct, BENCH_f_GT_pct = bench["f_IG"], bench["f_GC"], bench["f_GT"]
BENCH_phi = bench["phi"]
BENCH_lam_M, BENCH_lam_L = bench["lam_M"], bench["lam_L"]
BENCH_kM_pct = bench.get("kM", DEFAULT_BENCH["kM"])  # % of K owned by middle income
BENCH_htm_pct = bench["htm"]
BENCH_htmL_pct = bench.get("htmL", DEFAULT_BENCH["htmL"])  # low-income labor-tax rate, % of τⁿ
BENCH_gtM_pct = bench.get("gtM", DEFAULT_BENCH["gtM"])     # % of Gᵀ paid to middle income
BENCH_mw_pct = bench.get("mw", 0.0)  # minimum wage, % of the default benchmark's wᴸ (0 = none, item D5's switch off)
BENCH_n = bench.get("n_emp", np.inf)  # employers in the low-income market (inf = competitive)
BENCH_habit = bench.get("habit", 0.0)  # consumption habit of high-income households, η (0 = none)
# Item D6's choices: employers setting the low-income wage, np.inf = competitive.
N_EMP_CHOICES = (np.inf, 10.0, 5.0, 3.0, 2.0, 1.0)


def n_emp_label(n):
    if np.isinf(n):
        return L("∞ (competitive)", "∞ (경쟁)")
    return L("1 (monopsony)", "1 (수요독점)") if n == 1 else f"{n:.0f}"


# Item D5: a switch (no minimum wage / introduced) and, when introduced, its level as a %
# of the default benchmark's competitive low-income wage (a fixed level, WL_REF).
MW_OPTIONS = ("None", "Introduced")
MW_START = 110.0  # the level's starting value when the minimum wage is switched on


def mw_option_label(x):
    return L(x, {"None": "없음", "Introduced": "도입"}[x])


MW_LEVEL_LABEL = L("Minimum wage (% of the default benchmark's competitive low-income wage)",
                   "최저임금 (기본 기준 경제의 경쟁 저소득 가계 임금 대비 %)")
MW_HELP = L("None: no minimum wage, as in the default model. Introduced: a floor on the "
            "low-income hourly wage, set as a % of the competitive low-income wage in the "
            "default benchmark (a fixed level, whatever benchmark is in use). Below the market "
            "wage it has no effect. Above it, employers hire only up to where labor's marginal "
            "product equals the floor, so some low-income households who want to work find no "
            "job (unemployment). When employers set wages (item D6 in ⚙ Benchmark), a floor "
            "between their wage and the competitive wage raises employment instead.",
            "없음: 기본 모형처럼 최저임금이 없습니다. 도입: 저소득 가계 시간당 임금의 하한으로, 기본 기준 "
            "경제의 경쟁 저소득 가계 임금 대비 %로 정합니다(어떤 기준 경제를 쓰든 고정된 수준). "
            "시장임금보다 낮으면 효과가 없습니다. 시장임금보다 높으면 고용주는 노동의 한계생산물이 "
            "최저임금과 같아지는 만큼만 고용하므로, 일하고 싶은 저소득 가계 일부가 일자리를 얻지 "
            "못합니다(실업). 고용주가 임금을 정하면(⚙ 기준 경제의 항목 D6), 고용주의 임금과 경쟁 임금 "
            "사이의 최저임금은 오히려 고용을 늘립니다.")


# Item D7: at most 0.7, since at 0.8 many settings have no path without oscillations.
HABIT_LABEL = L("D7. Consumption habit of high-income households, η", "D7. 고소득 가계의 소비 습관, η")
HABIT_HELP = L("How strongly high-income households are used to last year's consumption. With "
               "habit they value only the part of X = Cᴴ + φ·Gᶜ above η times last year's X, "
               "so a sudden cut hurts more and they spread it over several years. η=0 (the "
               "default): no habit, as in the default model. η=0.4 a year matches a "
               "quarterly habit of about 0.8, the upper end of common values.\n\n"
               "**What it does:** in S2, consumption jumps less at year 0. "
               "Investment then jumps more, because output still jumps almost as much. "
               "Year-0 multipliers (S3) and accumulated welfare change too. **What it does not do:** "
               "long-run results (S1, long-run multipliers) stay the same, since in a steady "
               "state this year's consumption equals last year's. Middle- and low-income "
               "households have no habit: they spend all their income each year. See "
               "Appendix A.12.",
               "고소득 가계가 작년 소비에 얼마나 익숙해져 있는지를 나타냅니다. 습관이 있으면 "
               "X = Cᴴ + φ·Gᶜ 중 작년 X의 η배를 넘는 부분만 가치 있게 여기므로, 갑작스러운 소비 감소가 "
               "더 고통스러워 여러 해에 걸쳐 나누어 줄입니다. η=0(기본값): 기본 모형처럼 습관이 "
               "없습니다. 연간 η=0.4는 분기 기준 약 0.8로, 흔히 쓰이는 값 중 높은 편입니다.\n\n"
               "**바뀌는 것:** S2에서 0년 차 소비가 덜 뜁니다. 산출량은 여전히 거의 그대로 뛰므로 "
               "투자가 대신 더 크게 뜁니다. 0년 차 승수(S3)와 누적 후생도 바뀝니다. **바뀌지 않는 것:** "
               "정상상태에서는 올해 소비와 작년 소비가 같으므로 장기 결과(S1, 장기 승수)는 그대로입니다. "
               "중간소득과 저소득 가계는 매년 소득을 모두 쓰므로 습관이 없습니다. 부록 A.12를 보세요.")


def reset_to_benchmark():
    """Remount every sidebar widget at the benchmark and show its results at once."""
    st.session_state["reset_version"] += 1
    st.session_state.pop("applied", None)
    st.session_state.pop("carry", None)
    st.rerun()


@st.dialog(L("Set the benchmark economy", "기준 경제 설정"), width="large")
def benchmark_dialog():
    st.write(L("The benchmark is the economy Sections S1 and S2 compare against, and where "
               "**↺ Reset** takes the Control Panel. Your benchmark lasts until you "
               "reload the page and does not affect anyone else.",
               "기준 경제는 S1과 S2가 비교의 기준으로 삼는 경제이며, **↺ 초기화**를 누르면 "
               "제어판이 이 값으로 돌아갑니다. 직접 정한 기준 경제는 페이지를 새로 고칠 때까지 "
               "유지되며 다른 사용자에게는 영향을 주지 않습니다."))
    k = lambda name: f"bench_{name}_{st.session_state['reset_version']}"
    st.markdown(L("**A. Public expenditures**", "**A. 정부지출**"))
    with st.container(border=True):
        s_G_b = st.slider(L("A1. Government Size: G/Y (%)", "A1. 정부 규모: G/Y (%)"), 10.0, 49.0,
                          bench["s_G"], 1.0, key=k("s_G"))
        st.markdown(L("A2. Composition of expenditure (%)", "A2. 세출 구성 (%)"))
        c1, c2, c3 = st.columns(3)
        f_IG = c1.number_input(L("Investment Iᴳ (%)", "투자 Iᴳ (%)"), 0.0, 100.0, bench["f_IG"], 5.0,
                               key=k("f_IG"))
        f_GC = c2.number_input(L("In-kind Gᶜ (%)", "현물 Gᶜ (%)"), 0.0, 100.0, bench["f_GC"], 5.0,
                               key=k("f_GC"))
        f_GT = c3.number_input(L("Cash Gᵀ (%)", "현금 Gᵀ (%)"), 0.0, 100.0, bench["f_GT"], 5.0,
                               key=k("f_GT"))
        gtM_b = st.number_input(L("A3. Cash transfer to middle income (% of Gᵀ)",
                                  "A3. 중간소득 가계에 대한 현금이전 (Gᵀ 대비 %)"),
                                0.0, 100.0, float(bench.get("gtM", DEFAULT_BENCH["gtM"])), 5.0,
                                key=k("gtM"))
    st.markdown(L("**B. Public revenues**", "**B. 정부수입**"))
    with st.container(border=True):
        st.markdown(L("B1. Composition of revenue (%)", "B1. 세입 구성 (%)"))
        c1, c2, c3, c4 = st.columns(4)
        f_N = c1.number_input(L("Labor (%)", "노동소득세 (%)"), 0.0, 100.0, bench["f_N"], 5.0, key=k("f_N"))
        f_K = c2.number_input(L("Capital (%)", "자본소득세 (%)"), 0.0, 100.0, bench["f_K"], 5.0, key=k("f_K"))
        f_C = c3.number_input(L("Consumption (%)", "소비세 (%)"), 0.0, 100.0, bench["f_C"], 5.0,
                              key=k("f_C"))
        f_L = c4.number_input(L("Lump-sum (%)", "정액세 (%)"), 0.0, 100.0, bench["f_L"], 5.0,
                              key=k("f_L"))
        htm_b = st.number_input(L("B2. Middle-income labor-tax rate, h (% of high-income τⁿ)",
                                  "B2. 중간소득 가계의 노동소득세율, h (고소득 가계 τⁿ 대비 %)"),
                                0.0, 100.0, bench["htm"], 5.0, key=k("htm"))
        htmL_b = st.number_input(L("B3. Low-income labor-tax rate, hᴸ (% of high-income τⁿ)",
                                   "B3. 저소득 가계의 노동소득세율, hᴸ (고소득 가계 τⁿ 대비 %)"),
                                 0.0, 100.0, float(bench.get("htmL", DEFAULT_BENCH["htmL"])), 5.0,
                                 key=k("htmL"))
    st.markdown(L("**D. Exogenous parameters**", "**D. 외생 모수**"))
    with st.container(border=True):
        phi_b = st.slider(L("D1. Value of in-kind transfer Gᶜ, φ", "D1. 현물이전 Gᶜ의 가치, φ"),
                          0.0, 1.0, bench["phi"], 0.05, key=k("phi"))
        c1, c2 = st.columns(2)
        lam_M_b = c1.slider(L("D2a. Middle-income share, λᴹ", "D2a. 중간소득 비중, λᴹ"),
                            0.05, 0.85, bench["lam_M"], 0.05, key=k("lam_M"))
        lam_L_b = c2.slider(L("D2b. Low-income share, λᴸ", "D2b. 저소득 비중, λᴸ"),
                            0.05, 0.85, bench["lam_L"], 0.05, key=k("lam_L"))
        kM_b = st.slider(L("D3. Middle-income share of capital (%)", "D3. 중간소득 가계의 자본 지분 (%)"),
                         0.0, 90.0, float(bench.get("kM", DEFAULT_BENCH["kM"])), 5.0, key=k("kM"))
        theta_G_b = st.slider(L("D4. Public-capital productivity, θ_G", "D4. 공공자본 생산성, θ_G"),
                              0.00, 0.20, bench["theta_G"], 0.01, key=k("theta_G"))
        mw_on_b = st.radio(L("D5. Minimum wage", "D5. 최저임금"), MW_OPTIONS,
                           index=1 if bench.get("mw", 0.0) > 0 else 0,
                           format_func=mw_option_label, horizontal=True, key=k("mw_on"),
                           help=MW_HELP)
        mw_b = 0.0
        if mw_on_b == "Introduced":
            mw_b = st.slider(MW_LEVEL_LABEL, 50.0, 150.0, float(bench.get("mw", 0.0) or MW_START),
                             5.0, key=k("mw"))
        n_b = st.selectbox(
            L("D6. Employers in the low-income labor market, n",
              "D6. 저소득 노동시장의 고용주 수, n"),
            N_EMP_CHOICES, index=N_EMP_CHOICES.index(bench.get("n_emp", np.inf)),
            format_func=n_emp_label, key=k("n_emp"),
            help=L("How many employers compete for low-income workers (Cournot). With ∞ the "
                   "market is competitive and the wage equals labor's marginal product, as in "
                   "the default model. With fewer employers each one sees that hiring more "
                   "raises the wage it must pay, so the wage is set below the marginal product "
                   "(a markdown) and the employers keep the difference as profit, which goes "
                   "to the owners of capital. Applies to both (A) and (B).",
                   "저소득 근로자를 두고 경쟁하는 고용주의 수입니다(쿠르노 경쟁). ∞이면 시장이 "
                   "경쟁적이어서 기본 모형처럼 임금이 노동의 한계생산물과 같습니다. 고용주가 적으면 "
                   "각 고용주는 더 고용하면 지급할 임금이 오른다는 것을 알기 때문에 임금을 "
                   "한계생산물보다 낮게 정하고(마크다운), 그 차이를 이윤으로 가지며 이 이윤은 자본 "
                   "소유자에게 돌아갑니다. (A)와 (B) 모두에 적용됩니다."))
        habit_b = st.slider(HABIT_LABEL, 0.0, 0.7, float(bench.get("habit", 0.0)), 0.05,
                            key=k("habit"), help=HABIT_HELP)
    tax_sum, comp_sum = f_K + f_N + f_C + f_L, f_IG + f_GC + f_GT
    b1, b2 = st.columns(2)
    if b1.button(L("Apply", "적용"), type="primary", use_container_width=True):
        if tax_sum <= 0 or comp_sum <= 0:
            st.error(L("Each group of shares (A2 and B) needs at least one positive share.",
                       "각 비중 묶음(A2와 B)에는 양수인 비중이 하나 이상 있어야 합니다."))
            return
        if lam_M_b + lam_L_b >= 0.95:
            st.error(L("The middle- and low-income shares (D2a + D2b) must leave at least 5% "
                       "for high-income households.",
                       "중간소득과 저소득 가계의 비중(D2a + D2b)은 고소득 가계에 5% 이상을 남겨야 합니다."))
            return
        # Shares that don't add up to 100% are rescaled, as in the sidebar.
        st.session_state["bench"] = dict(
            f_K=100 * f_K / tax_sum, f_N=100 * f_N / tax_sum, f_C=100 * f_C / tax_sum,
            f_L=100 * f_L / tax_sum,
            theta_G=theta_G_b, s_G=s_G_b, f_IG=100 * f_IG / comp_sum,
            f_GC=100 * f_GC / comp_sum, f_GT=100 * f_GT / comp_sum, phi=phi_b, lam_M=lam_M_b,
            lam_L=lam_L_b, htm=htm_b, kM=kM_b, htmL=htmL_b, gtM=gtM_b, mw=mw_b, n_emp=n_b,
            habit=habit_b)
        reset_to_benchmark()
    if b2.button(L("Restore the default benchmark", "기본 기준 경제로 복원"), use_container_width=True):
        st.session_state.pop("bench", None)
        reset_to_benchmark()


# Compact sidebar: tighter spacing, smaller headings, no slider min/max labels,
# so every control fits on one screen.
st.sidebar.markdown("""<style>
section[data-testid="stSidebar"] [data-testid="stSidebarUserContent"] {padding-top: 0; padding-bottom: 1rem;}
section[data-testid="stSidebar"] [data-testid="stVerticalBlock"] {gap: 0.4rem;}
section[data-testid="stSidebar"] h2 {font-size: 1.25rem; line-height: 1.3; padding: 0 0 0.2rem; margin: 0; text-align: center;}
section[data-testid="stSidebar"] [data-testid="stWidgetLabel"] p {font-size: 0.95rem;}
section[data-testid="stSidebar"] input {font-size: 0.95rem;}
section[data-testid="stSidebar"] [data-testid="stSliderThumbValue"] {font-size: 0.95rem; font-family: inherit;}
section[data-testid="stSidebar"] [data-testid="stWidgetLabel"] p strong {font-size: 1rem;}
section[data-testid="stSidebar"] h3 {font-size: 1rem; line-height: 1.3; padding: 0.4rem 0 0.1rem; margin: 0;}
section[data-testid="stSidebar"] [data-testid="stHeading"] [data-testid="stMarkdownContainer"] {margin-bottom: 0;}
section[data-testid="stSidebar"] [data-testid="stSliderTickBar"] {display: none;}
section[data-testid="stSidebar"] .stButton button {min-height: 2.1rem; padding: 0.1rem 0.3rem; white-space: nowrap;}
section[data-testid="stSidebar"] .stButton button p {font-size: 0.85rem;}
section[data-testid="stSidebar"] [data-testid="stHorizontalBlock"] {gap: 0.4rem;}
</style>""", unsafe_allow_html=True)

st.sidebar.header(L("Control Panel", "제어판"))
st.sidebar.radio("Language / 언어", list(LANGS), format_func=LANGS.get, horizontal=True,
                 key="lang", on_change=switch_language, label_visibility="collapsed")
btn_c1, btn_c2, btn_c3 = st.sidebar.columns(3)
if btn_c1.button(L("↺ Reset", "↺ 초기화"), use_container_width=True,
                 help=L("Reset the Control Panel to the benchmark", "제어판을 기준 경제의 값으로 되돌립니다")):
    reset_to_benchmark()
run_clicked = btn_c2.button(L("▶ Run", "▶ 실행"), type="primary", use_container_width=True,
                            help=L("Run the simulation with these settings", "이 설정으로 시뮬레이션을 실행합니다"))
if btn_c3.button(L("⚙ Benchmark", "⚙ 기준 경제"), use_container_width=True,
                 help=L("Set the benchmark economy", "기준 경제를 설정합니다")):
    benchmark_dialog()
run_note = st.sidebar.empty()  # filled below once the widget values are known
if "bench" in st.session_state:
    st.sidebar.caption(L("Using your own benchmark economy.", "직접 정한 기준 경제를 사용 중입니다."))


# A. Public expenditures: A1 total G/Y and A2 its composition -----------
st.sidebar.subheader(L("A. Public expenditures", "A. 정부지출"))
a_box = st.sidebar.container(border=True)  # section A in its own box
s_G_new_pct = a_box.slider(
    L("A1. Government Size: G/Y (%)", "A1. 정부 규모: G/Y (%)"), 10.0, 49.0,
    dflt("s_G_new_pct", BENCH_s_G_pct), 1.0,
    help=L(f"Government spending before the change in item C. The benchmark is G/Y = "
           f"{BENCH_s_G_pct:.0f}%. The current economy that Sections S1 and S2 compare "
           "against the benchmark has G/Y = A1 + C1. Section S3 changes G/Y by item C "
           "from this level, and from the benchmark's.",
           f"항목 C의 변화 이전의 정부지출입니다. 기준 경제는 G/Y = {BENCH_s_G_pct:.0f}%입니다. "
           "S1과 S2가 기준 경제와 비교하는 현재 경제는 G/Y = A1 + C1입니다. S3은 이 수준과 "
           "기준 경제의 수준에서 각각 G/Y를 항목 C만큼 바꿉니다."),
    key=wkey("s_G_new_pct"))

# A2. Composition of expenditure -----------------------------------------------------
a_box.markdown(L("A2. Composition of expenditure (%)", "A2. 세출 구성 (%)"))
comp_c1, comp_c2, comp_c3 = a_box.columns(3)
in_IG = comp_c1.number_input(L("Invest. Iᴳ", "투자 Iᴳ"), 0.0, 100.0, dflt("in_IG", BENCH_f_IG_pct), 5.0,
                             key=wkey("in_IG"))
in_GC = comp_c2.number_input(L("In-kind Gᶜ", "현물 Gᶜ"), 0.0, 100.0, dflt("in_GC", BENCH_f_GC_pct), 5.0,
                             key=wkey("in_GC"))
in_GT = comp_c3.number_input(L("Cash Gᵀ", "현금 Gᵀ"), 0.0, 100.0, dflt("in_GT", BENCH_f_GT_pct), 5.0,
                             key=wkey("in_GT"))
comp_total = in_IG + in_GC + in_GT
if comp_total <= 0:
    a_box.error(L("At least one share must be positive; using 100% cash transfer.",
                       "양수인 비중이 하나 이상 있어야 합니다. 현금이전 100%를 사용합니다."))
    in_IG, in_GC, in_GT, comp_total = 0.0, 0.0, 100.0, 100.0
elif abs(comp_total - 100.0) > 1e-9:
    a_box.warning(L(f"The shares add up to {comp_total:.0f}%, not 100%, so they are "
                         "rescaled proportionally.",
                         f"비중의 합이 100%가 아니라 {comp_total:.0f}%이므로 비례적으로 조정됩니다."))
f_IG_pct = 100.0 * in_IG / comp_total
f_GC_pct = 100.0 * in_GC / comp_total
f_GT_pct = 100.0 * in_GT / comp_total
gtM_pct = a_box.number_input(
    L("A3. Cash transfer to middle income (% of Gᵀ)", "A3. 중간소득 가계에 대한 현금이전 (Gᵀ 대비 %)"),
    0.0, 100.0, float(dflt("gtM_pct", BENCH_gtM_pct)), 5.0,
    help=L("The share of the cash transfer Gᵀ paid to middle-income households; low-income "
           "households receive the rest. Each household of a type gets an equal amount: "
           "middle-income households g·Gᵀ/λᴹ each and low-income households (1−g)·Gᵀ/λᴸ "
           "each. The default, 20%, reflects that Korea's largest cash transfers, the "
           "national and basic pensions, reach well beyond the bottom 30%. 0% targets the "
           "whole cash transfer at low-income households.",
           "현금이전 Gᵀ 중 중간소득 가계에 지급되는 비중이며, 나머지는 저소득 가계가 받습니다. "
           "같은 유형의 가계는 같은 금액을 받습니다. 중간소득 가계는 하나가 g·Gᵀ/λᴹ를, 저소득 "
           "가계는 하나가 (1−g)·Gᵀ/λᴸ를 받습니다. 기본값 20%는 한국의 가장 큰 현금이전인 "
           "국민연금과 기초연금이 하위 30%를 훨씬 넘어 지급된다는 점을 반영합니다. 0%이면 현금이전 "
           "전부를 저소득 가계에 지급합니다."),
    key=wkey("gtM_pct"))

# B. Tax mix (financing rule) -----------------------------------------------------
TAX_HELP = L("Each tax raises this share of government spending G every year. The labor "
             "tax falls on wages: high-income households pay τⁿ, middle-income households "
             "τⁿᴹ = h·τⁿ and low-income households τⁿᴸ = hᴸ·τⁿ, with h and hᴸ set below. "
             "Think of it as income tax plus social contributions, which nearly every worker "
             "pays. The capital "
             "tax τᵏ falls on rental income from capital R·K, owned by high- and middle-income "
             "households (item D3). The consumption tax τᶜ falls on everyone's consumption. The lump-sum tax T "
             "is the same amount per person, paid by every household whatever it earns or "
             "buys, so it changes no one's reward for working or saving.",
             "각 세금은 매년 정부지출 G 중 이 비중만큼을 거둡니다. 노동소득세는 임금에 부과되며, "
             "고소득 가계는 τⁿ, 중간소득 가계는 τⁿᴹ = h·τⁿ, 저소득 가계는 τⁿᴸ = hᴸ·τⁿ를 냅니다"
             "(h와 hᴸ는 아래에서 정함). 거의 모든 근로자가 내는 소득세와 사회보험료를 합친 것으로 "
             "보면 됩니다. 자본소득세 τᵏ는 자본의 임대소득 R·K에 부과되며, 자본은 고소득과 "
             "중간소득 가계가 소유합니다(항목 D3). 소비세 τᶜ는 모든 가계의 소비에 부과됩니다. 정액세 T는 소득이나 "
             "소비와 관계없이 모든 가계가 1인당 같은 금액을 내므로, 누구의 노동이나 저축의 보상도 "
             "바꾸지 않습니다.")
st.sidebar.subheader(L("B. Public revenues", "B. 정부수입"), help=TAX_HELP)
b_box = st.sidebar.container(border=True)  # section B in its own box
b_box.markdown(L("B1. Composition of revenue (%)", "B1. 세입 구성 (%)"))
tax_c1, tax_c2 = b_box.columns(2)
in_N = tax_c1.number_input(L("Labor", "노동소득세"), 0.0, 100.0, dflt("in_N", BENCH_f_N_pct), 5.0,
                           key=wkey("in_N"))
in_K = tax_c2.number_input(L("Capital", "자본소득세"), 0.0, 100.0, dflt("in_K", BENCH_f_K_pct), 5.0,
                           key=wkey("in_K"))
tax_c3, tax_c4 = b_box.columns(2)
in_C = tax_c3.number_input(L("Consumption", "소비세"), 0.0, 100.0, dflt("in_C", BENCH_f_C_pct), 5.0,
                           key=wkey("in_C"))
in_L = tax_c4.number_input(L("Lump-sum", "정액세"), 0.0, 100.0, dflt("in_L", BENCH_f_L_pct), 5.0,
                           key=wkey("in_L"))
tax_total = in_K + in_N + in_C + in_L
if tax_total <= 0:
    b_box.error(L("At least one share must be positive; using the benchmark's shares.",
                       "양수인 비중이 하나 이상 있어야 합니다. 기준 경제의 비중을 사용합니다."))
    in_K, in_N, in_C, in_L = BENCH_f_K_pct, BENCH_f_N_pct, BENCH_f_C_pct, BENCH_f_L_pct
    tax_total = in_K + in_N + in_C + in_L
elif abs(tax_total - 100.0) > 1e-9:
    b_box.warning(L(f"The shares add up to {tax_total:.0f}%, not 100%, so they are "
                         "rescaled proportionally.",
                         f"비중의 합이 100%가 아니라 {tax_total:.0f}%이므로 비례적으로 조정됩니다."))
tax_mix_v = (in_K / tax_total, in_N / tax_total, in_C / tax_total, in_L / tax_total)
htm_pct = b_box.number_input(
    L("B2. Middle-income labor-tax rate, h (% of high-income τⁿ)",
      "B2. 중간소득 가계의 노동소득세율, h (고소득 가계 τⁿ 대비 %)"),
    0.0, 100.0, dflt("htm_pct", BENCH_htm_pct), 5.0,
    help=L("Middle-income households' labor-tax rate as a percentage of high-income "
           "households' rate: they pay τⁿᴹ = h·τⁿ on their wages. 50% means half the "
           "high-income rate; 100% means the same rate; 0% exempts them. A lower h makes the labor tax more "
           "progressive, but the high-income rate τⁿ must then rise to raise the same revenue.",
           "고소득 가계의 세율 대비 중간소득 가계의 노동소득세율(%)입니다. 이들은 임금에 "
           "τⁿᴹ = h·τⁿ를 냅니다. 50%는 고소득 가계 세율의 절반, 100%는 같은 세율, 0%는 면세를 "
           "뜻합니다. h가 낮을수록 노동소득세는 "
           "더 누진적이지만, 같은 세수를 거두려면 고소득 가계의 세율 τⁿ가 올라가야 합니다."),
    key=wkey("htm_pct"))
htmL_pct = b_box.number_input(
    L("B3. Low-income labor-tax rate, hᴸ (% of high-income τⁿ)",
      "B3. 저소득 가계의 노동소득세율, hᴸ (고소득 가계 τⁿ 대비 %)"),
    0.0, 100.0, float(dflt("htmL_pct", BENCH_htmL_pct)), 5.0,
    help=L("Low-income households' labor-tax rate as a percentage of high-income "
           "households' rate: they pay τⁿᴸ = hᴸ·τⁿ on their wages. The default, 20%, is "
           "about 8% of their wage: in Korea about a third of workers owe no income tax, "
           "but nearly all pay social contributions of about 9–10%, some of it offset by "
           "subsidies and tax credits for low earners. 0% exempts them.",
           "고소득 가계의 세율 대비 저소득 가계의 노동소득세율(%)입니다. 이들은 임금에 "
           "τⁿᴸ = hᴸ·τⁿ를 냅니다. 기본값 20%는 임금의 약 8%입니다. 한국에서는 근로자의 약 "
           "3분의 1이 소득세를 내지 않지만, 거의 모두가 약 9~10%의 사회보험료를 내며, 그중 일부는 "
           "저소득 근로자를 위한 보험료 지원과 세액공제로 상쇄됩니다. 0%이면 면세입니다."),
    key=wkey("htmL_pct"))

# C. Change in G/Y ------------------------------------------------------------
st.sidebar.subheader(L("C. Change in G/Y", "C. G/Y 변화"))
c_box = st.sidebar.container(border=True)  # section C in its own box
# C1. Down to -5 points: G/Y = A1 + C1 is at least 5%, so it stays positive.
dG_pct = c_box.number_input(
    L("C1. Change by %p", "C1. 변화폭 (%p)"), -5.0, 5.0, dflt("dG_pct", 0.0), 0.5,
    help=L("A change in G/Y, in percentage points, on top of item A1: positive is a rise "
           "in spending, negative a cut. Sections S1 and S2 use G/Y = A1 + C1 as the current "
           "economy. Section S3 computes the multipliers of this change, both from the "
           "benchmark's level and from A1, holding every other setting fixed. Item C2 sets "
           "how long it lasts.",
           "항목 A1에 더해지는 G/Y의 변화(%포인트)입니다. 양수는 지출 증가, 음수는 지출 "
           "삭감입니다. S1과 S2는 G/Y = A1 + C1을 현재 경제로 사용합니다. S3은 다른 설정을 "
           "모두 고정한 채 기준 경제의 수준과 A1에서 각각 이 변화의 승수를 계산합니다. "
           "변화의 지속 기간은 항목 C2에서 정합니다."),
    key=wkey("dG_pct"))

# C2 Duration of the change in item C (only the change is temporary; A1 stays). --
duration_label = c_box.radio(
    L("C2. Duration of the change", "C2. 변화의 지속 기간"), ["Permanent", "Temporary"],
    index=["Permanent", "Temporary"].index(dflt("duration_label", "Permanent")),
    format_func=lambda x: L(x, {"Permanent": "영구", "Temporary": "일시"}[x]),
    horizontal=True, key=wkey("duration_label"),
    help=L("Applies only to the change in item C1. Permanent: G/Y stays "
           "at A1 + C1. Temporary: G/Y is A1 + C1 for the chosen number "
           "of years and then returns to A1.",
           "항목 C1의 변화에만 적용됩니다. 영구: G/Y가 A1 + C1에 머뭅니다. 일시: G/Y가 정한 "
           "연수 동안 A1 + C1이었다가 A1로 돌아갑니다."))
permanent = duration_label == "Permanent"
duration_years = 4
if not permanent:
    duration_years = c_box.slider(L("Duration (years)", "기간 (년)"), 1, 20,
                                       dflt("duration_years", 4), 1, key=wkey("duration_years"))


# C3 Spending mix of the change, in percentage points of output. Left at zero, the
# change is split like the composition in item A2.
c_box.markdown(L("C3. Spending mix of the change (%p)", "C3. 변화분의 세출 배분 (%p)"), help=L(
    "How the change in item C1 splits across the three parts of G, in percentage points "
    "of output: e.g. a 1%p rise split 0.3, 0.5 and 0.2. If these don't add up to C1 they "
    "are rescaled proportionally; left at 0, the change is split like the composition in "
    "item A2.",
    "항목 C1의 변화를 G의 세 부분에 어떻게 나눌지를 산출량 대비 %포인트로 정합니다. 예: "
    "1%p 증가를 0.3, 0.5, 0.2로 나눔. 합이 C1과 다르면 비례적으로 조정되고, 모두 0이면 "
    "항목 A2의 구성대로 나뉩니다."))
dchg_c1, dchg_c2, dchg_c3 = c_box.columns(3)
in_dIG = dchg_c1.number_input(L("Invest. Iᴳ", "투자 Iᴳ"), -5.0, 5.0, dflt("in_dIG", 0.0), 0.1,
                              key=wkey("in_dIG"))
in_dGC = dchg_c2.number_input(L("In-kind Gᶜ", "현물 Gᶜ"), -5.0, 5.0, dflt("in_dGC", 0.0), 0.1,
                              key=wkey("in_dGC"))
in_dGT = dchg_c3.number_input(L("Cash Gᵀ", "현금 Gᵀ"), -5.0, 5.0, dflt("in_dGT", 0.0), 0.1,
                              key=wkey("in_dGT"))
dchg_total = in_dIG + in_dGC + in_dGT
if dG_pct == 0:
    if (in_dIG, in_dGC, in_dGT) != (0.0, 0.0, 0.0):
        c_box.info(L("C1 is 0, so there is no change to split and C3 is not used.",
                          "C1이 0이므로 나눌 변화가 없어 C3은 사용되지 않습니다."))
    dX_pct = (0.0, 0.0, 0.0)
elif abs(dchg_total) < 1e-12:
    dX_pct = tuple(dG_pct * f / 100.0 for f in (f_IG_pct, f_GC_pct, f_GT_pct))
else:
    if abs(dchg_total - dG_pct) > 1e-9:
        c_box.warning(L(f"C3 adds up to {dchg_total:+.2f}%p, not C1's {dG_pct:+.2f}%p, so it "
                             "is rescaled proportionally.",
                             f"C3의 합이 C1의 {dG_pct:+.2f}%p가 아니라 {dchg_total:+.2f}%p이므로 "
                             "비례적으로 조정됩니다."))
    dX_pct = tuple(dG_pct * x / dchg_total for x in (in_dIG, in_dGC, in_dGT))

# C4 Tax mix of the change: which taxes finance item C1. Left at zero, the change is
# financed like the rest of spending (item B1).
c_box.markdown(L("C4. Tax mix of the change (%p)", "C4. 변화분의 세입 구성 (%p)"), help=L(
    "Which taxes pay for the change in item C1 (or are cut, if C1 is negative), in "
    "percentage points of output: labor / capital / consumption / lump-sum, e.g. a 3%p rise "
    "paid 1, 0, 2 and 0. A tax may also be cut to swap it for another (e.g. 4, −1, 0, 0). "
    "Spending at A1 is still financed by item B1. A temporary change is financed by C4 "
    "while it lasts. If these don't add up to C1 they are rescaled proportionally; left at "
    "0, the change is financed like item B1.",
    "항목 C1의 변화를 어떤 세금으로 조달할지(C1이 음수이면 어떤 세금을 줄일지) 산출량 대비 "
    "%포인트로 정합니다: 노동 / 자본 / 소비 / 정액. 예: 3%p 증가를 1, 0, 2, 0으로 조달함. 한 "
    "세금을 줄여 다른 세금으로 바꿀 수도 있습니다(예: 4, −1, 0, 0). A1 수준의 지출은 여전히 "
    "항목 B1로 조달합니다. 일시적 변화는 그 기간 동안 C4로 조달합니다. 합이 C1과 다르면 "
    "비례적으로 조정되고, 모두 0이면 항목 B1처럼 조달합니다."))
dtax_c1, dtax_c2 = c_box.columns(2)
in_dN = dtax_c1.number_input(L("Labor", "노동소득세"), -5.0, 5.0, dflt("in_dN", 0.0), 0.1,
                             key=wkey("in_dN"))
in_dK = dtax_c2.number_input(L("Capital", "자본소득세"), -5.0, 5.0, dflt("in_dK", 0.0), 0.1,
                             key=wkey("in_dK"))
dtax_c3, dtax_c4 = c_box.columns(2)
in_dC = dtax_c3.number_input(L("Consumption", "소비세"), -5.0, 5.0, dflt("in_dC", 0.0), 0.1,
                             key=wkey("in_dC"))
in_dL = dtax_c4.number_input(L("Lump-sum", "정액세"), -5.0, 5.0, dflt("in_dL", 0.0), 0.1,
                             key=wkey("in_dL"))
dtax_total = in_dK + in_dN + in_dC + in_dL
dtax_mix_v = None  # None: the change is financed like item B1
if dG_pct == 0:
    if (in_dN, in_dK, in_dC, in_dL) != (0.0, 0.0, 0.0, 0.0):
        c_box.info(L("C1 is 0, so there is no change to finance and C4 is not used.",
                          "C1이 0이므로 조달할 변화가 없어 C4는 사용되지 않습니다."))
elif abs(dtax_total) > 1e-12:
    if abs(dtax_total - dG_pct) > 1e-9:
        c_box.warning(L(f"C4 adds up to {dtax_total:+.2f}%p, not C1's {dG_pct:+.2f}%p, so it "
                             "is rescaled proportionally.",
                             f"C4의 합이 C1의 {dG_pct:+.2f}%p가 아니라 {dtax_total:+.2f}%p이므로 "
                             "비례적으로 조정됩니다."))
    # shares of the change (capital, labor, consumption, lump-sum); negative = a tax cut
    dtax_mix_v = (in_dK / dtax_total, in_dN / dtax_total, in_dC / dtax_total,
                  in_dL / dtax_total)

# Exogenous parameters (items D1-D5 and D7): features of the economy rather than policy choices,
# grouped in their own box. -------------------------------------------------
st.sidebar.subheader(L("D. Exogenous parameters", "D. 외생 모수"))
exo_box = st.sidebar.container(border=True)

# D. Value of in-kind transfer to households -----------------------------------
phi = exo_box.slider(
    L("**D1. Value of in-kind transfer Gᶜ, φ**", "**D1. 현물이전 Gᶜ의 가치, φ**"), 0.0, 1.0,
    dflt("phi", BENCH_phi), 0.05,
    help=L("Utility is ln(C + φ·Gᶜ) + θ_L·ln(1−N). φ=0: Gᶜ is a pure drain. "
           "φ=1: Gᶜ is a perfect substitute for private consumption, "
           "so it crowds out C one-for-one.",
           "효용은 ln(C + φ·Gᶜ) + θ_L·ln(1−N)입니다. φ=0: Gᶜ는 순수한 낭비입니다. "
           "φ=1: Gᶜ는 민간소비의 완전대체재이므로 C를 일대일로 구축합니다."),
    key=wkey("phi"),
)

# E. Household types ----------------------------------------------------------
E_HELP = L("Three household types. **High income** (share λᴴ = 1 − λᴹ − λᴸ) own the rest "
           "of the capital and decide all saving; they pay the capital tax and the labor tax "
           "τⁿ and get no cash transfer. **Middle income** (λᴹ) own a fixed share of the "
           "capital (item D3) and receive its net payout, after the capital tax and "
           "reinvestment, but do not save on their own: they spend all their income each "
           "year; they pay the labor tax h·τⁿ and get part of the cash transfer (item A3). "
           "**Low income** (λᴸ) also spend all their income; they pay the labor tax hᴸ·τⁿ "
           "and receive the rest of the cash transfer Gᵀ. High- and middle-income households work in the primary labor market "
           "as two skill types (wᴴ > wᴹ); low-income households work in a separate secondary "
           "market (wᴸ < wᴹ). Everyone pays the consumption and lump-sum taxes and benefits "
           "from Gᶜ. Changing the shares also changes the wages, since each type's wage falls "
           "as more people supply its kind of labor.",
           "세 가지 가계 유형이 있습니다. **고소득 가계**(비중 λᴴ = 1 − λᴹ − λᴸ)는 나머지 자본을 "
           "소유하고 모든 저축을 결정하며, 자본소득세와 노동소득세 τⁿ를 내고 현금이전을 받지 "
           "않습니다. **중간소득 가계**(λᴹ)는 자본의 고정된 지분(항목 D3)을 소유하여 자본소득세와 "
           "재투자를 뺀 순배당을 받지만 스스로 저축하지는 않고, 매년 소득을 모두 지출하며, 노동소득세 "
           "h·τⁿ를 내며 현금이전의 일부(항목 A3)를 받습니다. **저소득 가계**(λᴸ)도 소득을 모두 "
           "지출하며, 노동소득세 hᴸ·τⁿ를 내고 현금이전 Gᵀ의 나머지를 받습니다. 고소득과 중간소득 가계는 1차 노동시장에서 두 "
           "숙련 유형으로 일하고(wᴴ > wᴹ), 저소득 가계는 분리된 2차 노동시장에서 일합니다(wᴸ < wᴹ). "
           "모두 소비세와 정액세를 내고 Gᶜ의 혜택을 받습니다. 비중을 바꾸면 임금도 바뀝니다. 같은 "
           "종류의 노동을 공급하는 사람이 많을수록 그 유형의 임금이 내려가기 때문입니다.")
lam_c1, lam_c2 = exo_box.columns(2)
lam_M = lam_c1.slider(L("**D2a. Middle-income share, λᴹ**", "**D2a. 중간소득 비중, λᴹ**"),
                      0.05, 0.85, dflt("lam_M", BENCH_lam_M), 0.05, help=E_HELP,
                      key=wkey("lam_M"))
lam_L = lam_c2.slider(L("**D2b. Low-income share, λᴸ**", "**D2b. 저소득 비중, λᴸ**"),
                      0.05, 0.85, dflt("lam_L", BENCH_lam_L), 0.05, help=E_HELP,
                      key=wkey("lam_L"))
exo_box.caption(L(f"High-income share λᴴ = 1 − λᴹ − λᴸ = {1 - lam_M - lam_L:.2f}",
                  f"고소득 비중 λᴴ = 1 − λᴹ − λᴸ = {1 - lam_M - lam_L:.2f}"))
kM_pct = exo_box.slider(
    L("**D3. Middle-income share of capital (%)**", "**D3. 중간소득 가계의 자본 지분 (%)**"),
    0.0, 90.0, float(dflt("kM_pct", BENCH_kM_pct)), 5.0,
    help=L("The share of private capital owned by middle-income households; high-income "
           "households own the rest, and low-income households none. Middle-income "
           "households hold their share passively, like a pension or fund account: each "
           "year they receive their share of the capital's after-tax rental income less "
           "the investment needed to keep and grow it, and spend it. High-income households "
           "decide how much to invest. The default, 30%, leaves high-income households 70% of "
           "the capital, close to Korea, where the top 20% hold about two thirds of net "
           "wealth.",
           "민간자본 중 중간소득 가계가 소유하는 비중입니다. 나머지는 고소득 가계가 소유하고, "
           "저소득 가계는 소유하지 않습니다. 중간소득 가계는 연금이나 펀드 계좌처럼 지분을 "
           "수동적으로 보유합니다. 매년 자본의 세후 임대소득에서 자본을 유지하고 늘리는 데 필요한 "
           "투자를 뺀 것 중 자기 지분을 받아 소비합니다. 얼마나 투자할지는 고소득 가계가 정합니다. "
           "기본값 30%이면 고소득 가계가 자본의 70%를 소유하며, 이는 상위 20%가 순자산의 약 3분의 "
           "2를 보유하는 한국과 비슷합니다."),
    key=wkey("kM_pct"))

# F. theta_G -----------------------------------------------------------------
theta_G = exo_box.slider(
    L("**D4. Public-capital productivity, θ_G**", "**D4. 공공자본 생산성, θ_G**"), 0.00, 0.20,
    dflt("theta_G", BENCH_theta_G), 0.01,
    help=L("Y = Ā·K^θK·(Kᴳ/K̄ᴳ)^θG·N₁^θ₁·N₂^θ₂, with public capital measured relative to a fixed "
           "reference K̄ᴳ of about half the benchmark's public capital, so a higher θG makes "
           "public capital more productive and raises output. θG=0 means public investment "
           "is a pure resource cost with no productivity effect. With θG>0, public "
           "investment (item A2) must be above 0%. Empirical estimates are mostly 0.05–0.15.",
           "Y = Ā·K^θK·(Kᴳ/K̄ᴳ)^θG·N₁^θ₁·N₂^θ₂이며, 공공자본은 기준 경제 공공자본의 약 절반인 고정된 "
           "기준량 K̄ᴳ에 대한 비율로 측정됩니다. 따라서 θG가 높을수록 공공자본의 생산성이 "
           "높아지고 산출량이 늘어납니다. θG=0이면 공공투자는 생산성 효과가 없는 순수한 "
           "자원 비용입니다. θG>0이면 공공투자(항목 A2)가 0%보다 커야 합니다. 실증 추정치는 "
           "대체로 0.05~0.15입니다."),
    key=wkey("theta_G"),
)

# D5. Minimum wage --------------------------------------------------------------
mw_on = exo_box.radio(
    L("**D5. Minimum wage**", "**D5. 최저임금**"), MW_OPTIONS,
    index=MW_OPTIONS.index(dflt("mw_on", "Introduced" if BENCH_mw_pct > 0 else "None")),
    format_func=mw_option_label, horizontal=True, key=wkey("mw_on"), help=MW_HELP)
mw_pct = 0.0  # 0 = no minimum wage
if mw_on == "Introduced":
    mw_pct = exo_box.slider(MW_LEVEL_LABEL, 50.0, 150.0,
                            float(dflt("mw_pct", BENCH_mw_pct or MW_START)), 5.0,
                            key=wkey("mw_pct"))
if np.isfinite(BENCH_n):
    exo_box.caption(L(f"D6. Employers in the low-income labor market: n = {n_emp_label(BENCH_n)} "
                      "(set in ⚙ Benchmark)",
                      f"D6. 저소득 노동시장의 고용주 수: n = {n_emp_label(BENCH_n)} (⚙ 기준 경제에서 설정)"))

# D7. Consumption habit ---------------------------------------------------------
habit = exo_box.slider(f"**{HABIT_LABEL}**", 0.0, 0.7, float(dflt("habit", BENCH_habit)), 0.05,
                       help=HABIT_HELP, key=wkey("habit"))

# The results use the settings last applied with the Run button, not the live
# widget values, so students can change several controls before re-solving.
current = dict(tax_mix_v=tax_mix_v, theta_G=theta_G,
               s_G_new_pct=s_G_new_pct, dG_pct=dG_pct, permanent=permanent,
               duration_years=duration_years, f_IG_pct=f_IG_pct, f_GC_pct=f_GC_pct,
               f_GT_pct=f_GT_pct, dX_pct=dX_pct, phi=phi, lam_M=lam_M, lam_L=lam_L,
               htm_pct=htm_pct, kM_pct=kM_pct, htmL_pct=htmL_pct, gtM_pct=gtM_pct,
               dtax_mix_v=dtax_mix_v, mw_pct=mw_pct, habit=habit)
if run_clicked or "applied" not in st.session_state:
    st.session_state["applied"] = current
applied = st.session_state["applied"]
if applied != current:
    run_note.warning(L("Settings changed. Click **▶ Run** to update the results.",
                       "설정이 바뀌었습니다. 결과를 갱신하려면 **▶ 실행**을 누르세요."))
(tax_mix_v, theta_G, s_G_new_pct, dG_pct, permanent, duration_years,
 f_IG_pct, f_GC_pct, f_GT_pct, dX_pct, phi, lam_M, lam_L, htm_pct, kM_pct, htmL_pct, gtM_pct,
 dtax_mix_v, mw_pct, habit) = (applied.get(k) for k in current)
mw_pct = mw_pct or 0.0  # settings applied before item D5 existed
habit = habit or 0.0    # and before item D7

# --------------------------------------------------------------------------
# Solve the model
# --------------------------------------------------------------------------

theta_N_v = theta_N
delta_v = delta_pct / 100.0
r_v = r_pct / 100.0
theta_G_v = theta_G
s_G_new_v = s_G_new_pct / 100.0
N_target_v = N_target_pct / 100.0
f_IG_v, f_GC_v, f_GT_v = f_IG_pct / 100.0, f_GC_pct / 100.0, f_GT_pct / 100.0
phi_v = phi
lam_M_v, lam_L_v = lam_M, lam_L
htm_v = htm_pct / 100.0
kM_v = kM_pct / 100.0
htmL_v, gtM_v = htmL_pct / 100.0, gtM_pct / 100.0
mw_v, BENCH_mw = mw_pct / 100.0, BENCH_mw_pct / 100.0
BENCH_htm = BENCH_htm_pct / 100.0
BENCH_kM = BENCH_kM_pct / 100.0
BENCH_htmL, BENCH_gtM = BENCH_htmL_pct / 100.0, BENCH_gtM_pct / 100.0
# G/Y = A1 + C1: the current economy of Sections S1 and S2, and the end point of
# Section S3's experiment, which starts from A1.
s_G_up_v = s_G_new_v + dG_pct / 100.0


def changed_composition(s_G, f_IG, f_GC, f_GT):
    """Composition (f_IG, f_GC, f_GT) of G after item C's change: each part of G/Y
    plus its change from item C3, as a share of the new total s_G + C1."""
    parts = [s_G * f + d / 100.0 for f, d in zip((f_IG, f_GC, f_GT), dX_pct)]
    if min(parts) < -1e-12:
        raise ValueError(L("Item C3 cuts a part of government spending below zero; make the "
                           "cut smaller or split it differently.",
                           "항목 C3이 정부지출의 한 부분을 0 아래로 줄입니다. 삭감을 줄이거나 "
                           "다르게 나누세요."))
    total = s_G + dG_pct / 100.0
    return tuple(max(x, 0.0) / total for x in parts)

def changed_tax_mix(s_G, mix):
    """Overall tax mix after item C's change: s_G·Y raised with `mix` (item B1) and the
    change C1·Y with item C4, as shares of the new total s_G + C1."""
    if dtax_mix_v is None:
        return mix
    total = s_G + dG_pct / 100.0
    new = [(s_G * f + dG_pct / 100.0 * d) / total for f, d in zip(mix, dtax_mix_v)]
    if min(new) < -1e-12:
        raise ValueError(L("Item C4 cuts a tax by more than it raises at A1 (item B1), so "
                           "that tax's revenue would be negative. Change C4 or B1.",
                           "항목 C4가 어떤 세금을 A1에서 걷는 것(항목 B1)보다 많이 줄여 그 "
                           "세수가 음수가 됩니다. C4나 B1을 바꾸세요."))
    return tuple(max(x, 0.0) for x in new)


BENCH_f_IG, BENCH_f_GC, BENCH_f_GT = BENCH_f_IG_pct / 100.0, BENCH_f_GC_pct / 100.0, BENCH_f_GT_pct / 100.0
BENCH_s_G = BENCH_s_G_pct / 100.0
BENCH_tax_mix = (BENCH_f_K_pct / 100.0, BENCH_f_N_pct / 100.0, BENCH_f_C_pct / 100.0,
                 BENCH_f_L_pct / 100.0)
# theta_L (the weight on leisure), theta_N2 (the secondary labor market's share of
# income) and alpha_H (the weight of high-income labor in the primary market) are
# calibrated once, in the default benchmark: there hours are N_target, wᴹ = ½·wᴴ and
# wᴸ = ½·wᴹ. They are then held fixed for every other setting -- if each sidebar
# configuration recalibrated them, hours and wage gaps would always land back on their
# targets by construction, silently masking any real response to composition/
# financing/θ_G/φ/household shares. Holding them fixed lets hours and wages move
# honestly, and makes Section S3's starting point the same as Section S1's column (B).
#
# Public capital enters production relative to a fixed reference level K̄ᴳ,
# Y = Ā·K^θK·(Kᴳ/K̄ᴳ)^θG·N₁^θ₁·N₂^θ₂, which is the model's
# Y = A·K^θK·(Kᴳ)^θG·N₁^θ₁·N₂^θ₂ with A = Ā·K̄ᴳ^(-θG). K̄ᴳ is half the public capital of
# the benchmark economy without the public-capital effect (θG=0), so the benchmark has
# Kᴳ/K̄ᴳ > 1 and a higher θG raises output. The TFP level Ā only sets the units: it
# makes the default benchmark's GDP ₩3,000 trillion, and leaves every ratio unchanged.
@st.cache_data(show_spinner=False)
def benchmark_calibration(theta_N, delta, r, s_G, f_IG, f_GC, f_GT, tax_mix, N_target,
                           phi, lam_M, lam_L, theta_G, htm, kM, htmL, gtM):
    """(K̄ᴳ, Ā, theta_L, theta_N2, alpha_H) for the fixed benchmark. Every input is a
    benchmark constant, so the result is identical for all users and all reruns; the
    calibration is the app's slowest step, so it is computed once per server."""
    kw = dict(s_GC=s_G * f_GC, phi=phi, lam_M=lam_M, lam_L=lam_L, htm_share=htm, sigma=SIGMA,
              kshare_M=kM, htm_share_L=htmL, gt_share_M=gtM)

    def calibrated_ss(A, theta_G_):
        th_L, th_2, a_H = calibrate(theta_N, delta, r, A, theta_G_, s_G * f_IG, s_G * f_GT,
                                    tax_mix, N_target, WAGE_M_TO_H, WAGE_L_TO_M, **kw)
        ss = steady_state_for_policy(theta_N, th_2, delta, r, A, theta_G_, s_G, f_IG, f_GT,
                                     th_L, tax_mix, a_H, f_GC=f_GC, phi=phi, lam_M=lam_M,
                                     lam_L=lam_L, htm_share=htm, sigma=SIGMA, kshare_M=kM,
                                     htm_share_L=htmL, gt_share_M=gtM)
        return ss, (th_L, th_2, a_H)

    # At given hours, Y is proportional to A^(1/(1 − θK − θG)), so each step rescales
    # TFP to reach Y_TARGET; the calibrated θ_L, θ₂ and α do not depend on it.
    ss0, _ = calibrated_ss(1.0, 0.0)
    A_bar = (Y_TARGET / ss0.Y) ** ss0.theta_N
    KG_ref = 0.5 * calibrated_ss(A_bar, 0.0)[0].KG
    ss1, _ = calibrated_ss(A_bar * KG_ref ** -theta_G, theta_G)
    A_bar *= (Y_TARGET / ss1.Y) ** (ss1.theta_N - theta_G)
    _, params = calibrated_ss(A_bar * KG_ref ** -theta_G, theta_G)
    return (KG_ref, A_bar) + params


P = DEFAULT_BENCH  # calibrate to the default benchmark, whatever benchmark is in use
KG_ref, A_bar, theta_L_bench, theta_N2_bench, alpha_H_bench = benchmark_calibration(
    theta_N, delta_pct / 100.0, BENCH_r_pct / 100.0, P["s_G"] / 100.0, P["f_IG"] / 100.0,
    P["f_GC"] / 100.0, P["f_GT"] / 100.0,
    (P["f_K"] / 100.0, P["f_N"] / 100.0, P["f_C"] / 100.0, P["f_L"] / 100.0),
    N_target_pct / 100.0, P["phi"], P["lam_M"], P["lam_L"], P["theta_G"], P["htm"] / 100.0,
    P["kM"] / 100.0, P["htmL"] / 100.0, P["gtM"] / 100.0)
A_bench = A_bar * KG_ref ** -BENCH_theta_G
A_v = A_bar * KG_ref ** -theta_G_v


def ss_policy(A, theta_G, s_G, f, tax_mix, phi, lam_M, lam_L, htm, kM, htmL, gtM, mw=0.0,
              n_emp=np.inf, habit=0.0):
    """Steady state at G/Y = s_G with composition f = (f_IG, f_GC, f_GT), using the
    benchmark's calibrated preferences and technology. mw is the minimum wage as a share
    of WL_REF (item D5; 0 = none), n_emp the employers in the low-income market (item D6),
    habit high-income households' η (item D7), which changes only paths from or to it."""
    ss = steady_state_for_policy(theta_N_v, theta_N2_bench, delta_v, r_v, A, theta_G, s_G,
                                 f[0], f[2], theta_L_bench, tax_mix, alpha_H_bench,
                                 f_GC=f[1], phi=phi, lam_M=lam_M, lam_L=lam_L,
                                 htm_share=htm, sigma=SIGMA, kshare_M=kM,
                                 htm_share_L=htmL, gt_share_M=gtM, n_emp=n_emp,
                                 wbar=mw * WL_REF)
    return replace(ss, habit=habit)


# Item D5's reference: the low-income wage in the default benchmark (competitive, no
# minimum wage), a fixed level whatever benchmark is in use.
WL_REF = 0.0
WL_REF = ss_policy(A_bar * KG_ref ** -P["theta_G"], P["theta_G"], P["s_G"] / 100.0,
                   (P["f_IG"] / 100.0, P["f_GC"] / 100.0, P["f_GT"] / 100.0),
                   (P["f_K"] / 100.0, P["f_N"] / 100.0, P["f_C"] / 100.0, P["f_L"] / 100.0),
                   P["phi"], P["lam_M"], P["lam_L"], P["htm"] / 100.0, P["kM"] / 100.0,
                   P["htmL"] / 100.0, P["gtM"] / 100.0).wL
# Items D5 and D6 switch on the wage-setting model; the default runs the original one.
LM_ACTIVE = bool(mw_v > 0 or BENCH_mw > 0 or np.isfinite(BENCH_n))


error = None

# Why each failure happens, in economic terms: (text the model's message contains,
# explanation, what to change). The first match wins.
FAILURE_ECONOMICS = [
    ("capital-tax rate must be below",
     L("The capital tax must raise its share of G from rental income R·K, and in this "
       "model rental income is always θ_K = 42% of output. So the capital-tax rate is "
       "τᵏ = (capital tax's share × G/Y) / 0.42. Once the capital tax's share times G/Y "
       "reaches 42% of output, τᵏ would have to be 100% or more. Then owners of capital "
       "keep none of the rent, so the after-tax return (1−τᵏ)·R can never cover the "
       "interest rate plus depreciation, r + δ. Nobody would hold capital, the capital "
       "stock would wear away to zero, and with it output and the tax base itself: the "
       "tax destroys what it taxes, so no long-run equilibrium exists. Long before 100%, "
       "a high τᵏ already shrinks the capital stock sharply.",
       "자본소득세는 G 중 자기 몫을 임대소득 R·K에서 거두어야 하는데, 이 모형에서 임대소득은 "
       "항상 산출량의 θ_K = 42%입니다. 따라서 자본소득세율은 τᵏ = (자본소득세의 비중 × G/Y) / "
       "0.42입니다. 자본소득세의 비중과 G/Y의 곱이 산출량의 42%에 이르면 τᵏ는 100% 이상이 "
       "되어야 합니다. 그러면 자본 소유자는 임대료를 하나도 갖지 못하므로 세후 수익률 "
       "(1−τᵏ)·R은 결코 이자율과 감가상각률의 합 r + δ를 감당할 수 없습니다. 아무도 자본을 "
       "보유하지 않으려 하고, 자본스톡은 닳아서 0이 되며, 산출량과 과세 기반도 함께 "
       "사라집니다. 세금이 과세 대상을 파괴하므로 장기균형이 존재하지 않습니다. 100%에 "
       "이르기 훨씬 전에도 높은 τᵏ는 이미 자본스톡을 크게 줄입니다."),
     L("Lower the capital tax's share (item B) and move it to the labor or consumption "
       "tax, or lower G/Y (item A1 + C1).",
       "자본소득세의 비중(항목 B)을 낮추어 노동소득세나 소비세로 옮기거나, G/Y(항목 A1 + C1)를 "
       "낮추세요.")),
    ("labor-tax rate",
     L("The labor tax must raise its share of G from wages, and the wage bill is only "
       "θ_N = 58% of output. Middle- and low-income households pay only the shares h and "
       "hᴸ of the rate, so the effective base is smaller "
       "still, mostly high-income wages. When the rate high-income households must pay "
       "reaches 100%, an hour of their work earns nothing after tax, so they would not "
       "work at all; without their work there is far less output and no high-income "
       "wages to tax. A tax that takes all of the reward for working cannot raise the "
       "revenue, so no equilibrium exists. This is the far side of the Laffer curve.",
       "노동소득세는 G 중 자기 몫을 임금에서 거두어야 하는데, 임금 총액은 산출량의 θ_N = 58%에 "
       "불과합니다. 중간소득과 저소득 가계는 세율의 h와 hᴸ만큼만 내므로, "
       "실질적인 과세 기반은 더 작아 주로 고소득 가계의 임금입니다. 고소득 가계가 내야 할 세율이 "
       "100%에 이르면 이들의 한 시간 노동의 세후 소득이 0이 되어 전혀 일하지 않습니다. 그러면 "
       "산출량이 크게 줄고 과세할 고소득 임금도 없습니다. 노동의 보상을 모두 가져가는 세금은 "
       "필요한 세수를 거둘 수 없으므로 균형이 존재하지 않습니다. 이는 래퍼 곡선의 반대편입니다."),
     L("Lower the labor tax's share (item B) and move it to the capital or consumption "
       "tax, raise the middle- or low-income rate h or hᴸ (items B2, B3), or lower G/Y "
       "(item A1 + C1).",
       "노동소득세의 비중(항목 B)을 낮추어 자본소득세나 소비세로 옮기거나, 중간소득 가계의 "
       "세율 h(항목 B)를 높이거나, G/Y(항목 A1 + C1)를 낮추세요.")),
    ("firms need public capital",
     L("Production is Y = A·K^θK·(Kᴳ)^θG·N₁^θ₁·N₂^θ₂. With θ_G > 0, public capital Kᴳ is an "
       "essential input, as in any Cobb-Douglas technology: with no Kᴳ at all, output is "
       "zero however much private capital and labor there are. Public capital wears out "
       "at the rate δ every year, so without public investment it shrinks to zero in the "
       "long run, and so does output.",
       "생산함수는 Y = A·K^θK·(Kᴳ)^θG·N₁^θ₁·N₂^θ₂입니다. θ_G > 0이면 공공자본 Kᴳ는 모든 콥-더글러스 "
       "기술에서처럼 필수 투입물입니다. Kᴳ가 전혀 없으면 민간자본과 노동이 아무리 많아도 "
       "산출량은 0입니다. 공공자본은 매년 δ의 비율로 닳으므로, 공공투자가 없으면 장기에 0으로 "
       "줄어들고 산출량도 0이 됩니다."),
     L("Give public investment a positive share (item A2, or keep item C3 from cutting it "
       "to zero), or set θ_G = 0 (item D4) so that public capital is not productive.",
       "공공투자에 양의 비중을 주거나(항목 A2, 또는 항목 C3이 이를 0까지 줄이지 않게 함), "
       "θ_G = 0(항목 D4)으로 두어 공공자본이 생산적이지 않게 하세요.")),
    ("consumption share <= 0",
     L("Output has four uses: Y = C + I + Iᴳ + Gᶜ. In the long run private investment I "
       "must replace the capital that wears out, I = δ·K, and the capital stock is pinned "
       "down by the after-tax return to capital. Public investment Iᴳ and in-kind transfer "
       "Gᶜ use up output directly (cash transfer Gᵀ only moves income, so it does not). "
       "Here private investment plus the resource-using parts of G already take all of "
       "output, so nothing is left for private consumption, which cannot be zero or "
       "negative.",
       "산출량의 용도는 네 가지입니다: Y = C + I + Iᴳ + Gᶜ. 장기에 민간투자 I는 닳는 자본을 "
       "대체해야 하므로 I = δ·K이며, 자본스톡은 자본의 세후 수익률로 결정됩니다. 공공투자 Iᴳ와 "
       "현물이전 Gᶜ는 산출량을 직접 사용합니다(현금이전 Gᵀ는 소득을 옮길 뿐이므로 사용하지 "
       "않습니다). 여기서는 민간투자와 자원을 사용하는 G의 부분이 이미 산출량을 모두 차지하여 "
       "민간소비에 남는 것이 없는데, 민간소비는 0이거나 음수일 수 없습니다."),
     L("Lower G/Y (item A1 + C1), or move spending from public investment or in-kind "
       "transfer toward cash transfer (items A2 and C3).",
       "G/Y(항목 A1 + C1)를 낮추거나, 지출을 공공투자나 현물이전에서 현금이전으로 옮기세요"
       "(항목 A2와 C3).")),
    ("high-income hours",
     L("High-income households choose hours by equating the value of leisure with what an "
       "hour of work buys: θ_L·(Cᴴ + φ·Gᶜ)/(1 − Nᴴ) = (1−τⁿ)·wᴴ/(1+τᶜ). Their consumption Cᴴ "
       "is what is left of the economy's private consumption after middle- and low-income "
       "households consume. Here their effective consumption, Cᴴ + φ·Gᶜ, is so large "
       "relative to their after-tax wage that they would want more leisure than all of "
       "their time, that is, negative hours. Several forces push this way: they own most "
       "of the capital, so the smaller their share λᴴ the richer each of them is (a strong "
       "income effect); high labor and consumption taxes cut what an hour of work buys; "
       "and a high φ makes in-kind transfer count as their own consumption. Hours cannot "
       "be negative, so no equilibrium exists.",
       "고소득 가계는 여가의 가치를 한 시간 노동으로 살 수 있는 것과 같게 하여 노동시간을 "
       "정합니다: θ_L·(Cᴴ + φ·Gᶜ)/(1 − Nᴴ) = (1−τⁿ)·wᴴ/(1+τᶜ). 이들의 소비 Cᴴ는 경제의 민간소비에서 "
       "중간소득과 저소득 가계가 소비하고 남은 것입니다. 여기서는 이들의 실효 소비 Cᴴ + φ·Gᶜ가 "
       "세후 임금에 비해 너무 커서, 주어진 시간 전부보다 많은 여가, 즉 음의 노동시간을 원합니다. "
       "여러 힘이 이 방향으로 작용합니다. 이들은 자본 대부분을 소유하므로 비중 λᴴ가 작을수록 각자가 "
       "더 부유하고(강한 소득효과), 높은 노동소득세와 소비세는 한 시간 노동으로 살 수 있는 것을 "
       "줄이며, 높은 φ는 현물이전을 자신의 소비처럼 여기게 합니다. 노동시간은 음수일 수 없으므로 "
       "균형이 존재하지 않습니다."),
     L("Raise the high-income share λᴴ (lower D2a or D2b), or lower the labor or consumption "
       "tax's share (item B), G/Y (item A1 + C1), or φ (item D1).",
       "고소득 가계의 비중 λᴴ를 높이거나(D2a 또는 D2b를 낮춤), 노동소득세나 소비세의 비중(항목 B), "
       "G/Y(항목 A1 + C1), 또는 φ(항목 D1)를 낮추세요.")),
    ("consumption of one household type",
     L("Private consumption C is shared among the three types: "
       "C = λᴴ·Cᴴ + λᴹ·Cᴹ + λᴸ·Cᴸ. Middle- and low-income households consume their "
       "after-tax wages and their parts of the cash transfer Gᵀ. "
       "Here their consumption alone exceeds the economy's private consumption, so "
       "high-income households would be left with zero or negative consumption, which is "
       "impossible; or the lump-sum tax leaves a middle- or low-income household with "
       "nothing to consume.",
       "민간소비 C는 세 유형이 나누어 씁니다: C = λᴴ·Cᴴ + λᴹ·Cᴹ + λᴸ·Cᴸ. 중간소득과 저소득 "
       "가계는 세후 임금과 현금이전 Gᵀ 중 자기 몫을 소비합니다. 여기서는 이들의 "
       "소비만으로 경제의 민간소비를 넘어서므로 고소득 가계에는 0이나 음의 소비가 남는데, 이는 "
       "불가능합니다. 또는 정액세 때문에 중간소득이나 저소득 가계에 소비할 것이 남지 않습니다."),
     L("Lower the cash-transfer share (items A2 and C3), the lump-sum tax's share (item B), "
       "the middle- and low-income shares (items D2a and D2b), or G/Y (item A1 + C1).",
       "현금이전의 비중(항목 A2와 C3), 정액세의 비중(항목 B), 중간소득과 저소득 가계의 비중"
       "(항목 D2a와 D2b), 또는 G/Y(항목 A1 + C1)를 낮추세요.")),
    ("Household shares",
     L("The three household shares must add up to 1, so the high-income share is "
       "λᴴ = 1 − λᴹ − λᴸ. With these settings it is zero or negative: there would be no "
       "one to own the capital.",
       "세 가계 비중의 합은 1이어야 하므로 고소득 가계의 비중은 λᴴ = 1 − λᴹ − λᴸ입니다. 이 "
       "설정에서는 그 값이 0 이하여서 자본을 소유할 사람이 없습니다."),
     L("Lower the middle- or low-income share (items D2a and D2b).",
       "중간소득이나 저소득 가계의 비중(항목 D2a와 D2b)을 낮추세요.")),
    ("no equilibrium for these settings",
     L("The model's equations have no solution near these settings: no combination of "
       "hours and tax rates lets every household choose its hours, every market clear and "
       "each tax raise its share of G at once.",
       "이 설정 근처에서는 모형의 방정식에 해가 없습니다. 모든 가계가 노동시간을 고르고, 모든 "
       "시장이 청산되며, 각 세금이 G 중 자기 몫을 거두는 노동시간과 세율의 조합이 없습니다."),
     L("Move the settings back toward the benchmark (↺ Reset), then change them in smaller steps.",
       "설정을 기준 경제 쪽으로 되돌린 뒤(↺ 초기화) 더 작게 바꾸어 보세요.")),
    (("cuts a part of government spending below zero", "0 아래로 줄입니다"),
     L("Item C3 lowers one part of G by more than that part's current level. Spending "
       "cannot be negative: negative public investment would mean selling off public "
       "capital every year, negative in-kind transfer would mean households hand goods to "
       "the government, and negative cash transfer would be a tax, not a transfer.",
       "항목 C3이 G의 한 부분을 그 부분의 현재 수준보다 더 많이 줄입니다. 지출은 음수일 수 "
       "없습니다. 음의 공공투자는 매년 공공자본을 팔아 치우는 것이고, 음의 현물이전은 가계가 "
       "정부에 재화를 건네는 것이며, 음의 현금이전은 이전이 아니라 세금입니다."),
     L("Make the cut (C1) smaller, or split it differently across the parts (C3).",
       "삭감(C1)을 줄이거나, 각 부분에 다르게 나누세요(C3).")),
    ("not saddle-path stable",
     L("The steady states themselves exist; what fails is the path between them. "
       "High-income households save by looking ahead: how much they consume today depends on the "
       "after-tax return they expect tomorrow. Normally exactly one path of consumption "
       "leads the economy to the new steady state (the saddle path). But here the budget "
       "must balance every year with taxes on capital and labor, so tax rates move with "
       "the tax base: if households expect less work and capital tomorrow, tomorrow's "
       "rates must rise to raise the same revenue, which lowers the after-tax reward to "
       "working and saving, which makes the expectation come true. When G/Y and the "
       "capital and labor taxes are high, this feedback is strong enough that the "
       "economy no longer has a unique converging path (Schmitt-Grohé and Uribe, 1997, "
       "show the same for balanced-budget rules with income taxes). The consumption tax "
       "does not feed back this way, since it does not tax saving, and public investment "
       "raises the tax base over time, which weakens the feedback.",
       "정상상태 자체는 존재하며, 실패하는 것은 그 사이의 경로입니다. 고소득 가계는 앞을 "
       "내다보며 저축합니다. 오늘 얼마나 소비할지는 내일 기대하는 세후 수익률에 달려 있습니다. "
       "보통은 경제를 새 정상상태로 이끄는 소비 경로가 정확히 하나 있습니다(안장경로). 그러나 "
       "여기서는 예산이 매년 자본과 노동에 대한 세금으로 균형을 이루어야 하므로 세율이 과세 "
       "기반과 함께 움직입니다. 가계가 내일 노동과 자본이 줄어들 것으로 기대하면, 같은 세수를 "
       "거두기 위해 내일의 세율이 올라야 하고, 이는 노동과 저축의 세후 보상을 낮추어 그 기대를 "
       "실현시킵니다. G/Y와 자본소득세·노동소득세가 높으면 이 되먹임이 충분히 강해져 경제에 "
       "더 이상 유일한 수렴 경로가 없습니다(Schmitt-Grohé and Uribe, 1997은 소득세를 사용하는 "
       "균형예산 규칙에서 같은 결과를 보였습니다). 소비세는 저축에 과세하지 않으므로 이런 "
       "되먹임을 만들지 않으며, 공공투자는 시간이 지나며 과세 기반을 키워 되먹임을 "
       "약화합니다."),
     L("Lower G/Y (item A1 + C1), raise the consumption tax's share (item B), raise the "
       "public-investment share (item A2), or lower the consumption habit η if you use it "
       "(item D7).",
       "G/Y(항목 A1 + C1)를 낮추거나, 소비세의 비중(항목 B) 또는 공공투자의 비중(항목 A2)을 "
       "높이세요. 소비 습관을 쓰고 있다면 η(항목 D7)를 낮추어도 됩니다.")),
    ("Complex eigenvalues",
     L("The path from the old to the new steady state would oscillate: capital and "
       "consumption would overshoot and swing back and forth around the new steady "
       "state. This happens when the year-to-year feedback between tax rates and the tax "
       "base, described for the saddle path, is strong but not quite strong enough to "
       "remove the saddle path altogether. This simplified solver handles only paths that "
       "converge without oscillating.",
       "기존 정상상태에서 새 정상상태로 가는 경로가 진동합니다. 자본과 소비가 새 정상상태를 "
       "지나쳤다가 그 주위를 오르내립니다. 이는 안장경로에서 설명한 세율과 과세 기반 사이의 "
       "해마다의 되먹임이 강하지만 안장경로를 완전히 없앨 만큼 강하지는 않을 때 나타납니다. "
       "이 단순화된 풀이 방법은 진동 없이 수렴하는 경로만 다룹니다."),
     L("Lower G/Y (item A1 + C1), the capital and labor taxes' shares (item B), or the "
       "consumption habit η if you use it (item D7).",
       "G/Y(항목 A1 + C1), 자본소득세와 노동소득세의 비중(항목 B), 또는 소비 습관을 쓰고 있다면 "
       "η(항목 D7)를 낮추세요.")),
    ("non-wage income must be positive",
     L("When employers set the low-income wage (item D6), how far they push it below "
       "labor's marginal product depends on how strongly low-income hours respond to the "
       "wage, and that response comes from non-wage income: the cash transfer less the "
       "lump-sum tax, plus the value of in-kind transfer. Here the lump-sum tax takes more "
       "than all of that, so low-income households would keep working however low the wage "
       "went, and employers could push the wage toward zero: no equilibrium wage exists.",
       "고용주가 저소득 가계의 임금을 정하면(항목 D6), 임금을 노동의 한계생산물보다 얼마나 낮출지는 "
       "저소득 가계의 노동시간이 임금에 얼마나 반응하는지에 달려 있고, 그 반응은 비근로소득, 즉 "
       "현금이전에서 정액세를 뺀 것과 현물이전의 가치에서 나옵니다. 여기서는 정액세가 그 전부보다 "
       "많이 가져가므로 저소득 가계는 임금이 아무리 낮아져도 계속 일하고, 고용주는 임금을 0 쪽으로 "
       "낮출 수 있습니다. 따라서 균형 임금이 존재하지 않습니다."),
     L("Lower the lump-sum tax's share (item B), raise the cash-transfer share (items A2 and "
       "C3), or set n = ∞ in ⚙ Benchmark (item D6).",
       "정액세의 비중(항목 B)을 낮추거나, 현금이전의 비중(항목 A2와 C3)을 높이거나, ⚙ 기준 경제에서 "
       "n = ∞로 두세요(항목 D6).")),
    ("cash transfer does not cover the lump-sum tax",
     L("A minimum wage (item D5) above the competitive wage leaves some low-income "
       "households without a job. They live on their part of the cash transfer less the "
       "lump-sum tax. Here the lump-sum tax is larger, so they would have nothing, or less "
       "than nothing, to consume.",
       "경쟁 임금보다 높은 최저임금(항목 D5)은 저소득 가계 일부를 실업 상태로 만듭니다. 이들은 "
       "현금이전 중 자기 몫에서 정액세를 뺀 것으로 생활합니다. 여기서는 정액세가 더 커서 이들에게 "
       "소비할 것이 남지 않거나 음수가 됩니다."),
     L("Lower the lump-sum tax's share (item B) or the minimum wage (item D5), or raise the "
       "cash-transfer share (items A2 and C3).",
       "정액세의 비중(항목 B)이나 최저임금(항목 D5)을 낮추거나, 현금이전의 비중(항목 A2와 C3)을 "
       "높이세요.")),
]


def explain_failure(message):
    """The model's message plus why it happens, in economic terms, and what to change.
    A key may be a tuple of alternatives (the English and Korean wording of a message)."""
    for key, why, fix in FAILURE_ECONOMICS:
        if any(k in message for k in (key if isinstance(key, tuple) else (key,))):
            return (f"{message}\n\n" + L("**Why this fails, in economic terms.** ",
                                         "**경제학적으로 실패하는 이유.** ") + why + "\n\n"
                    + L("**What to change.** ", "**바꿀 것.** ") + fix)
    return message


path_error = None
experiment = None
ss_old = ss_new = path = None


def section2_experiment(**kw):
    """Section S3's ΔG/Y experiment at the current sidebar settings."""
    return run_experiment(
        theta_N=theta_N_v, theta_N2=theta_N2_bench, delta=delta_v, r=r_v, A=A_v,
        theta_G=theta_G_v, s_G_old=s_G_new_v, s_G_new=s_G_up_v, f_IG=f_IG_v, f_GT=f_GT_v,
        theta_L=theta_L_bench, alpha_H=alpha_H_bench, financing=tax_mix_v, T_sim=200,
        f_GC=f_GC_v, phi=phi_v, lam_M=lam_M_v, lam_L=lam_L_v, f_new=f_up_v,
        htm_share=htm_v, sigma=SIGMA, kshare_M=kM_v, htm_share_L=htmL_v, gt_share_M=gtM_v,
        financing_change=dtax_mix_v, n_emp=BENCH_n, wbar=mw_v * WL_REF, habit=habit, **kw)


CURRENT = dict(A=A_v, theta_G=theta_G_v, tax_mix=tax_mix_v, phi=phi_v, lam_M=lam_M_v,
               lam_L=lam_L_v, htm=htm_v, kM=kM_v, htmL=htmL_v, gtM=gtM_v, mw=mw_v,
               n_emp=BENCH_n, habit=habit)  # the current settings, for ss_policy
try:
    # The current economy's composition after item C's change (A1 + C1, split by C3).
    f_up_v = changed_composition(s_G_new_v, f_IG_v, f_GC_v, f_GT_v)
    tax_mix_up_v = changed_tax_mix(s_G_new_v, tax_mix_v)  # and its tax mix (B1 on A1, C4 on C1)
    experiment = section2_experiment(permanent=permanent, duration_years=duration_years)
    ss_old, ss_new, path = experiment.ss_old, experiment.ss_new, experiment.path
except ValueError as exc:  # the steady state itself is infeasible
    error = str(exc)
except RuntimeError as exc:  # raised by _solve_saddle_path only
    # The transition-path solver can lose saddle-path stability at extreme tax
    # rates (very high capital- or labor-tax rates, especially with a low investment share)
    # even though the two steady states themselves are perfectly well-defined --
    # fall back to the steady states alone, so S3's long-run multipliers still
    # work; only its impact column needs the path and shows a scoped note below
    # instead of taking down the whole page.
    try:
        ss_old = ss_policy(s_G=s_G_new_v, f=(f_IG_v, f_GC_v, f_GT_v), **CURRENT)
        ss_new = ss_policy(s_G=s_G_up_v, f=f_up_v, **dict(CURRENT, tax_mix=tax_mix_up_v))
        path_error = str(exc)
    except Exception as exc2:  # noqa: BLE001 -- steady state itself is infeasible
        error = str(exc2)

st.title(L("Fiscal Policy PBL Simulator 2.0", "재정정책 PBL 시뮬레이터 2.0"))
st.caption(L("Public Economics · Prof. Dr. Gyun Cheol Gu", "공공경제학 · 구균철 교수"))

if error:
    st.error(L("These parameters don't yield a valid equilibrium: ",
               "이 모수에서는 유효한 균형이 존재하지 않습니다: ") + explain_failure(error))
    st.stop()

if path_error:
    st.warning(
        L("⚠️ At these settings the transition path cannot be computed. ",
          "⚠️ 이 설정에서는 이행경로를 계산할 수 없습니다. ")
        + explain_failure(path_error)
        + L("\n\nThe **steady-state comparisons and long-run multipliers below are still "
            "exact**; only the transition-path charts and impact multipliers need a "
            "converging path and are skipped.",
            "\n\n아래의 **정상상태 비교와 장기 승수는 여전히 정확합니다**. 수렴하는 경로가 "
            "필요한 이행경로 그래프와 충격 승수만 생략됩니다.")
    )

REGIME_NOTE = L(
    "Note: in year(s) {years} of {where}, the low-income labor market leaves the regime of "
    "the steady state the path is computed around (for example, the minimum wage stops or "
    "starts binding as capital adjusts). The path is approximate in those years.",
    "참고: {where}의 {years}년 차에는 저소득 노동시장이 경로 계산의 기준이 되는 정상상태의 "
    "체제를 벗어납니다(예: 자본이 조정되면서 최저임금이 구속력을 잃거나 갖게 됨). 그 해들의 경로는 "
    "근사치입니다.")


def regime_note(pth, where):
    """A note when a path leaves its steady state's labor-market regime (items D5/D6)."""
    breaks = getattr(pth, "regime_breaks", ()) if pth is not None else ()
    if breaks:
        years = (f"{breaks[0]}–{breaks[-1]}" if breaks[-1] - breaks[0] == len(breaks) - 1
                 else ", ".join(str(t) for t in breaks[:8]) + ("…" if len(breaks) > 8 else ""))
        st.info(REGIME_NOTE.format(years=years, where=where))


regime_note(path, L("Section S3's path", "S3의 경로"))

# --------------------------------------------------------------------------
# Fixed benchmark steady state (the BENCH_* scenario defined at the top of the
# sidebar): a genuinely fixed reference point, independent of every sidebar
# control, so S1 below always shows *some* difference when composition,
# financing, θ_G, φ, or λ are moved -- not just when G/Y is.
# --------------------------------------------------------------------------

benchmark_error = None
ss_benchmark = None
ss_current = None
ss_reverted = None
cumulative_path = None
try:
    ss_benchmark = ss_policy(A_bench, BENCH_theta_G, BENCH_s_G, (BENCH_f_IG, BENCH_f_GC, BENCH_f_GT),
                             BENCH_tax_mix, BENCH_phi, BENCH_lam_M, BENCH_lam_L, BENCH_htm,
                             BENCH_kM, BENCH_htmL, BENCH_gtM, mw=BENCH_mw, n_emp=BENCH_n,
                             habit=BENCH_habit)
    # The same (benchmark) calibration is used for "current settings" -- see theta_L_bench.
    # The current economy: the sidebar's settings with G/Y = A1 + C1.
    ss_current = ss_policy(s_G=s_G_up_v, f=f_up_v,
                           **dict(CURRENT, tax_mix=changed_tax_mix(s_G_new_v, tax_mix_v)))
    # "Reverted" state under a TEMPORARY change in item C1: the current settings at
    # G/Y = A1, where G/Y returns once the change ends -- the true long-run anchor,
    # since financing/composition/θ_G don't revert (see regime_transition_path).
    ss_reverted = ss_policy(s_G=s_G_new_v, f=(f_IG_v, f_GC_v, f_GT_v), **CURRENT)
    if dtax_mix_v is not None:  # a temporary change is financed by item C4 while it lasts
        ss_reverted = replace(ss_reverted, tax_mix_d=dtax_mix_v)
except Exception as exc:  # noqa: BLE001
    benchmark_error = str(exc)

def settings_comparison():
    """HTML table of the benchmark (A) vs the settings last applied with Run (B),
    with every changed item highlighted, plus a list of the changes for each section.
    Item C plays a different role by section: in S1/S2 it is part of (B) only
    (G/Y = A1 + C1), while S3 applies it to both (A) and (B), each from its own A1."""
    def num(x):
        return f"{x:.2f}".rstrip("0").rstrip(".")

    def diff(a, b, unit=""):
        d = b - a
        return f"{'+' if d > 0 else '−'}{num(abs(d))}{unit}"

    def triple(xs):
        return " / ".join(num(x) for x in xs)

    rows = []  # (item, benchmark, current, change or "", short summary of the change)

    def add(item, a, b, unit="", dunit=""):
        chg = diff(a, b, dunit) if abs(b - a) > 1e-9 else ""
        rows.append((item, num(a) + unit, num(b) + unit, chg,
                     f"{num(a)}{unit} → {num(b)}{unit}"))

    def add3(item, a, b, unit="", dunit=""):
        changed = any(abs(y - x) > 1e-9 for x, y in zip(a, b))
        chg = " / ".join(diff(x, y) for x, y in zip(a, b)) + dunit if changed else ""
        rows.append((item, triple(a) + unit, triple(b) + unit, chg,
                     f"{triple(a)}{unit} → {triple(b)}{unit}"))

    add(L("A1. Government Size: G/Y", "A1. 정부 규모: G/Y"), BENCH_s_G_pct, s_G_new_pct, "%", "%p")
    add3(L("A2. Composition of expenditure: Iᴳ / Gᶜ / Gᵀ", "A2. 세출 구성: Iᴳ / Gᶜ / Gᵀ"),
         (BENCH_f_IG_pct, BENCH_f_GC_pct, BENCH_f_GT_pct), (f_IG_pct, f_GC_pct, f_GT_pct),
         "%", "%p")
    add(L("A3. Cash transfer to middle income", "A3. 중간소득 가계에 대한 현금이전"),
        BENCH_gtM_pct, gtM_pct, L("% of Gᵀ", "% (Gᵀ 대비)"), "%p")
    k, n, c, ls = (100 * x for x in tax_mix_v)
    add3(L("B1. Composition of revenue: labor / capital / consumption / lump-sum",
           "B1. 세입 구성: 노동 / 자본 / 소비 / 정액"),
         (BENCH_f_N_pct, BENCH_f_K_pct, BENCH_f_C_pct, BENCH_f_L_pct), (n, k, c, ls), "%", "%p")
    add(L("B2. Middle-income labor-tax rate, h", "B2. 중간소득 가계의 노동소득세율, h"),
        BENCH_htm_pct, htm_pct, L("% of τⁿ", "% (τⁿ 대비)"), "%p")
    add(L("B3. Low-income labor-tax rate, hᴸ", "B3. 저소득 가계의 노동소득세율, hᴸ"),
        BENCH_htmL_pct, htmL_pct, L("% of τⁿ", "% (τⁿ 대비)"), "%p")
    how = (L("permanent", "영구") if permanent
           else L(f"temporary, {duration_years} year(s)", f"일시, {duration_years}년"))
    shock = f"{diff(0, dG_pct, '%p')}, {how}; {L('split', '구성')} {triple(dX_pct)}%p"
    if dtax_mix_v is None:
        shock += L("; financed like B1", "; B1처럼 조달")
    else:
        dk, dn, dc, dl = (dG_pct * x for x in dtax_mix_v)
        shock += L("; financed ", "; 조달 ") + " / ".join(f"{x:.2f}" for x in (dn, dk, dc, dl)) + "%p"
    c_item = L("C. Change in G/Y (C1–C4)", "C. G/Y 변화 (C1~C4)")
    if dG_pct == 0:
        rows.append((c_item, L("none", "없음"), L("none", "없음"), "", ""))
    else:
        rows.append((c_item,
                     L("S1/S2: none<br>S3: same as (B), ", "S1/S2: 없음<br>S3: (B)와 같음, ")
                     + f"G/Y {num(BENCH_s_G_pct)}% → {num(BENCH_s_G_pct + dG_pct)}%",
                     f"{shock}<br>G/Y {num(s_G_new_pct)}% → {num(s_G_new_pct + dG_pct)}%",
                     L("S1/S2: part of (B) only<br>S3: applied to both",
                       "S1/S2: (B)에만 포함<br>S3: 둘 다에 적용"),
                     f"{diff(0, dG_pct, '%p')} ({how})"))
    add(L("D1. Value of in-kind transfer, φ", "D1. 현물이전의 가치, φ"), BENCH_phi, phi)
    add(L("D2a. Middle-income share, λᴹ", "D2a. 중간소득 가계의 비중, λᴹ"), BENCH_lam_M, lam_M)
    add(L("D2b. Low-income share, λᴸ", "D2b. 저소득 가계의 비중, λᴸ"), BENCH_lam_L, lam_L)
    add(L("D3. Middle-income share of capital", "D3. 중간소득 가계의 자본 지분"), BENCH_kM_pct, kM_pct, "%", "%p")
    add(L("D4. Public-capital productivity, θ_G", "D4. 공공자본 생산성, θ_G"), BENCH_theta_G, theta_G)
    if LM_ACTIVE:
        def mw_text(v):
            return num(v) + L("% of default wᴸ", "% (기본 wᴸ 대비)") if v > 0 else L("None", "없음")
        if abs(mw_pct - BENCH_mw_pct) < 1e-9:
            mw_chg = ""
        elif BENCH_mw_pct > 0 and mw_pct > 0:
            mw_chg = diff(BENCH_mw_pct, mw_pct, "%p")
        else:
            mw_chg = L("introduced", "도입") if mw_pct > 0 else L("removed", "폐지")
        rows.append((L("D5. Minimum wage", "D5. 최저임금"), mw_text(BENCH_mw_pct), mw_text(mw_pct),
                     mw_chg, f"{mw_text(BENCH_mw_pct)} → {mw_text(mw_pct)}"))
        rows.append((L("D6. Employers in the low-income labor market, n",
                       "D6. 저소득 노동시장의 고용주 수, n"),
                     n_emp_label(BENCH_n), n_emp_label(BENCH_n), "", ""))
    if habit > 0 or BENCH_habit > 0:
        add(HABIT_LABEL, BENCH_habit, habit)

    changes = [f"{r[0].split('. ')[0]} {r[4]}" for r in rows if r[3]]
    s3_changes = [x for x in changes if not x.startswith("C ")]
    if changes:
        s12 = L("**S1/S2 compare the benchmark (A) with these changes (B):** ",
                "**S1/S2는 기준 경제 (A)와 다음 변화를 반영한 (B)를 비교합니다:** ") \
            + "; ".join(changes) + "."
    else:
        s12 = L("**The current settings are the benchmark**, so (A) and (B) are the same "
                "economy. Change a Control Panel item and click **▶ Run** to compare.",
                "**현재 설정이 기준 경제와 같으므로** (A)와 (B)는 같은 경제입니다. 비교하려면 "
                "제어판의 항목을 바꾸고 **▶ 실행**을 누르세요.")
    if dG_pct == 0:
        s3 = L("**S3** needs a change in G/Y (item C1 ≠ 0).", "**S3**에는 G/Y의 변화(항목 C1 ≠ 0)가 필요합니다.")
    elif s3_changes:
        s3 = L(f"**S3 applies the same change in G/Y ({shock}) to both (A) and (B)**, so its "
               "multipliers differ only because of: ",
               f"**S3은 같은 G/Y 변화({shock})를 (A)와 (B)에 모두 적용하므로**, 두 승수는 다음 "
               "차이 때문에만 달라집니다: ") + "; ".join(s3_changes) + "."
    else:
        s3 = L(f"**S3 applies the same change in G/Y ({shock}) to both (A) and (B)**; nothing "
               "else differs, so their multipliers are identical.",
               f"**S3은 같은 G/Y 변화({shock})를 (A)와 (B)에 모두 적용합니다.** 다른 차이가 "
               "없으므로 두 승수는 같습니다.")
    st.markdown(s12 + "  \n" + s3)

    head = ("<tr><th class='item'>" + L("Item", "항목") + "</th><th>" + L("(A) Benchmark", "(A) 기준 경제")
            + (L(" (your own)", " (직접 설정)") if "bench" in st.session_state else "")
            + "</th><th>" + L("(B) Current settings", "(B) 현재 설정") + "</th><th>"
            + L("Change, (B) − (A)", "변화, (B) − (A)") + "</th></tr>")
    body = "".join(
        f"<tr class='{'chg' if chg else ''}'><td class='item'>{item}</td>"
        f"<td>{a}</td><td>{'<b>' + b + '</b>' if chg else b}</td>"
        f"<td class='delta'>{'<b>' + chg + '</b>' if chg else '—'}</td></tr>"
        for item, a, b, chg, _ in rows)
    st.markdown(
        "<style>"
        ".cmp-table{width:100%;border-collapse:collapse;font-size:0.92rem;}"
        ".cmp-table th,.cmp-table td{padding:0.3rem 0.6rem;text-align:center;}"
        ".cmp-table .item{text-align:left;}"
        ".cmp-table tr.chg td{background:rgba(255,170,0,0.22) !important;}"
        ".cmp-table tr.chg td.item{box-shadow:inset 4px 0 0 #f0a000;font-weight:600;}"
        ".cmp-table tr.chg td.delta{color:#e08600;}"
        "</style>"
        f"<table class='cmp-table'>{head}{body}</table>", unsafe_allow_html=True)
    st.caption(L("Highlighted rows differ from the benchmark. The table shows the settings "
                 "last applied with ▶ Run; items rescaled to 100% are shown after rescaling.",
                 "강조된 행은 기준 경제와 다른 항목입니다. 표는 마지막으로 ▶ 실행을 눌렀을 때의 "
                 "설정을 보여 주며, 100%로 조정된 항목은 조정 후의 값으로 표시됩니다."))


st.subheader(L("What Is Being Compared", "무엇을 비교하는가"))
settings_comparison()

st.info(L(
    "**What this page compares.** **S1** and **S2** compare two economies: **(A) the "
    "benchmark**, a fixed reference economy (described under S1; change it with "
    "⚙ Benchmark), and **(B) the economy under the Control Panel's current settings** (items "
    "A-D), with G/Y = A1 + C1. S1 compares their long-run equilibria; S2 follows the "
    "economy year by year as it moves from (A) to (B). **S3** changes only government "
    "spending, by item C (a rise or a cut, split as in item C3, for the time set in item "
    "C2), in both (A) and "
    "the current settings at A1, and compares how much each variable changes per dollar "
    "of the change in spending (the multiplier).",
    "**이 페이지가 비교하는 것.** **S1**과 **S2**는 두 경제를 비교합니다. **(A) 기준 경제**는 "
    "고정된 참조 경제이며(S1에 설명되어 있고, ⚙ 기준 경제로 바꿀 수 있음), **(B)는 제어판의 "
    "현재 설정(항목 A~D)을 따르는 경제**로 G/Y = A1 + C1입니다. S1은 두 경제의 장기균형을 "
    "비교하고, S2는 경제가 (A)에서 (B)로 옮겨 가는 과정을 해마다 따라갑니다. **S3**은 "
    "(A)와 A1에서의 현재 설정 모두에서 정부지출만 항목 C만큼 바꾸고(증가 또는 삭감, 항목 C3의 "
    "구성, 항목 C2의 기간), 지출 변화 1원당 각 변수가 얼마나 변하는지(승수)를 비교합니다."))
st.subheader(L("S1. Comparison between Old and New Equilibrium", "S1. 기존 균형과 새 균형의 비교"))
st.write(L("Exact solution of the model's long-run (“great ratios”) "
           f"equilibrium: the **benchmark scenario** (tax revenue {BENCH_f_N_pct:.0f}% labor "
           f"tax, {BENCH_f_K_pct:.0f}% capital tax, {BENCH_f_C_pct:.0f}% consumption tax, "
           f"{BENCH_f_L_pct:.0f}% lump-sum tax; "
           f"θ_G={BENCH_theta_G:.2f}, r={BENCH_r_pct:.2f}%, G/Y={BENCH_s_G_pct:.0f}% split into "
           f"{BENCH_f_IG_pct:.0f}% public investment, {BENCH_f_GC_pct:.0f}% in-kind transfer and "
           f"{BENCH_f_GT_pct:.0f}% cash transfer, φ={BENCH_phi:.2f}, household shares "
           f"λᴴ/λᴹ/λᴸ = {1 - BENCH_lam_M - BENCH_lam_L:.2f}/{BENCH_lam_M:.2f}/{BENCH_lam_L:.2f}, "
           f"middle-income labor-tax rate h={BENCH_htm_pct:.0f}% of the high-income rate, "
           f"low-income rate hᴸ={BENCH_htmL_pct:.0f}%, middle-income share of capital "
           f"{BENCH_kM_pct:.0f}% and of the cash transfer {BENCH_gtM_pct:.0f}%; "
           "θ_N=0.58, δ=10%) vs. **whatever the Control Panel is currently set to**. The "
           "default benchmark is calibrated to Korea-like data: GDP ₩3,000 trillion, "
           "government spending ₩900 trillion, C/Y = 50%, hours one third of time, "
           "wᴹ = ½·wᴴ and wᴸ = ½·wᴹ. Levels are in ₩ trillion; per-person amounts and "
           f"wages in ₩ million per person, for a population of {POPULATION_MILLION} million.",
           "모형의 장기(“대비율”) 균형을 정확히 푼 결과입니다. **기준 시나리오**"
           f"(세수 구성 노동소득세 {BENCH_f_N_pct:.0f}%, 자본소득세 {BENCH_f_K_pct:.0f}%, "
           f"소비세 {BENCH_f_C_pct:.0f}%, 정액세 {BENCH_f_L_pct:.0f}%; θ_G={BENCH_theta_G:.2f}, "
           f"r={BENCH_r_pct:.2f}%, "
           f"G/Y={BENCH_s_G_pct:.0f}%를 공공투자 {BENCH_f_IG_pct:.0f}%, 현물이전 "
           f"{BENCH_f_GC_pct:.0f}%, 현금이전 {BENCH_f_GT_pct:.0f}%로 나눔, φ={BENCH_phi:.2f}, "
           f"가계 비중 λᴴ/λᴹ/λᴸ = {1 - BENCH_lam_M - BENCH_lam_L:.2f}/{BENCH_lam_M:.2f}/"
           f"{BENCH_lam_L:.2f}, 중간소득 가계의 노동소득세율 h=고소득 가계의 {BENCH_htm_pct:.0f}%, "
           f"저소득 가계의 세율 hᴸ={BENCH_htmL_pct:.0f}%, 중간소득 가계의 자본 지분 {BENCH_kM_pct:.0f}%와 "
           f"현금이전 지분 {BENCH_gtM_pct:.0f}%; "
           "θ_N=0.58, δ=10%)와 **제어판의 현재 설정**을 비교합니다. 기본 기준 경제는 한국과 비슷한 "
           "자료에 맞추어 보정했습니다: GDP 3,000조 원, 정부지출 900조 원, C/Y = 50%, 노동시간은 "
           "시간의 3분의 1, wᴹ = ½·wᴴ, wᴸ = ½·wᴹ. 수준은 조 원 단위이며, 1인당 금액과 임금은 "
           f"인구 {POPULATION_MILLION}백만 명 기준 1인당 백만 원 단위입니다."))
if not permanent:
    st.info(L(f"**The change in item C1 is temporary (item C2).** G/Y is A1 + C1 = "
              f"{s_G_new_pct + dG_pct:.1f}% for {duration_years} year(s) and then returns to "
              f"A1's {s_G_new_pct:.1f}%, while the other current settings stay. So column (B) "
              "is the equilibrium the economy ends at: the current settings with G/Y = A1. The "
              "years don't change that equilibrium, but they do change the path to it and so "
              "the accumulated welfare rows, which add up the same path as S2.",
              f"**항목 C1의 변화는 일시적입니다(항목 C2).** G/Y는 {duration_years}년 동안 "
              f"A1 + C1 = {s_G_new_pct + dG_pct:.1f}%였다가 A1의 {s_G_new_pct:.1f}%로 돌아가며, "
              "다른 현재 설정은 그대로입니다. 따라서 (B) 열은 경제가 최종적으로 도달하는 균형, 즉 "
              "G/Y = A1인 현재 설정입니다. 기간은 이 균형을 바꾸지 않지만 그곳까지의 경로를 "
              "바꾸므로, S2와 같은 경로를 합산하는 누적 후생 행을 바꿉니다."))

if benchmark_error:
    st.error(L("Could not compute the benchmark steady state: ", "기준 경제의 정상상태를 계산할 수 없습니다: ")
             + explain_failure(benchmark_error))
else:
    bench_left_label = L("(A) Benchmark's initial equilibrium", "(A) 기준 경제의 초기 균형")
    bench_right_label = (L("(B) Current settings' long-run equilibrium", "(B) 현재 설정의 장기균형")
                         if permanent else
                         L(f"(B) Current settings' long-run equilibrium, G/Y back at A1 = {s_G_new_pct:.1f}%",
                           f"(B) 현재 설정의 장기균형, G/Y는 A1 = {s_G_new_pct:.1f}%로 복귀"))
    # With a temporary change (item C2) G/Y returns to A1, so the economy settles at
    # ss_reverted: the current settings at G/Y = A1, as in S2.
    ss_B = ss_current if permanent else ss_reverted
    bench_pct_label = L("(C) % or %p change", "(C) 변화율(%) 또는 변화폭(%p)")

    bench_rows = equilibrium_rows(ss_benchmark)
    current_rows = equilibrium_rows(ss_B)
    # Welfare as an index, (A) = 100: (B) is 100 plus the consumption-equivalent gain of
    # living in steady state (B) rather than (A), so the % change column is that gain.
    out_bench = household_outcomes(ss_benchmark, np.zeros((7, 1)))
    gains_ss = welfare_gains(out_bench, household_outcomes(ss_B, np.zeros((7, 1))),
                             1.0 / (1.0 + r_v), theta_L_bench, phi_v, long_run=True, last_year=0)
    # Accumulated: lifetime welfare along the move from (A) to (B), years of
    # adjustment included, permanent or temporary per item C2 (the same path and
    # sum as S2's accumulated panels).
    try:
        s1_path = regime_transition_path(ss_benchmark, ss_current, ss_reverted=ss_reverted,
                                         permanent=permanent, duration_years=duration_years,
                                         T_sim=200)
        gains_acc = welfare_gains(out_bench, household_outcomes(ss_B, s1_path.state),
                                  1.0 / (1.0 + r_v), theta_L_bench, phi_v)
    except Exception:  # noqa: BLE001
        gains_acc = {k: np.nan for k in ("H", "M", "L", "all")}
    WELFARE_TYPES = ((L("per high-income household", "고소득 가계 1인당"), "H", "#0d9488"),
                     (L("per middle-income household", "중간소득 가계 1인당"), "M", "#7c3aed"),
                     (L("per low-income household", "저소득 가계 1인당"), "L", "#db2777"),
                     (L("per person, average", "1인당 평균"), "all", "#2563eb"))
    for label, k, _ in WELFARE_TYPES:
        for part, gains in ((L("new equilibrium", "새 균형"), gains_ss),
                            (L("accumulated, old to new equilibrium", "누적, 기존 균형에서 새 균형까지"),
                             gains_acc)):
            var = L(f"Welfare index, {label}: {part} (A = 100)", f"후생지수, {label}: {part} (A = 100)")
            bench_rows.append((L("Welfare", "후생"), var, 100.0))
            current_rows.append((L("Welfare", "후생"), var, 100.0 + gains[k]))
    if LM_ACTIVE:  # items D5/D6 in use: rows after Welfare keep rows 1-63 unchanged
        bench_rows += labor_market_rows(ss_benchmark)
        current_rows += labor_market_rows(ss_B)
    CAT, VAR = L("Category", "구분"), L("Variable", "변수")
    bench_table = pd.DataFrame({
        CAT: [cat for cat, _, _ in bench_rows],
        VAR: numbered(bench_rows),
        bench_left_label: [x for _, _, x in bench_rows],
        bench_right_label: [x for _, _, x in current_rows],
    })
    bench_both_zero = (bench_table[bench_left_label] == 0) & (bench_table[bench_right_label] == 0)
    bench_table[bench_pct_label] = 100 * (bench_table[bench_right_label] / bench_table[bench_left_label].replace(0, np.nan) - 1)
    bench_table.loc[bench_both_zero, bench_pct_label] = 0.0
    # The bar chart below keeps the % change of every row. In the table, rates measured
    # in % (interest, rental and tax rates) show their change in percentage points, and
    # the Gini rows show the difference (B) − (A), since a % change of a rate or of a
    # Gini coefficient is hard to read.
    bench_pct_change = bench_table[bench_pct_label].copy()
    # Rates measured in % ("... rate ... (%)", "...율 ... (%)") and the Gini rows.
    pp_rows = ((bench_table[VAR].str.contains(" rate") | bench_table[VAR].str.contains("율"))
               & bench_table[VAR].str.strip().str.endswith("(%)"))
    gini_rows = bench_table[VAR].str.contains("Gini coefficient|지니계수")
    diff_rows = pp_rows | gini_rows
    bench_table.loc[diff_rows, bench_pct_label] = (bench_table.loc[diff_rows, bench_right_label]
                                                   - bench_table.loc[diff_rows, bench_left_label])

    NA = L("n/a", "해당 없음")
    st.dataframe(
        bench_table.style
        .format("{:.4f}", subset=[bench_left_label, bench_right_label], na_rep=NA)
        .format("{:+.2f}%", subset=pd.IndexSlice[~diff_rows, [bench_pct_label]], na_rep=NA)
        .format("{:+.2f}%p", subset=pd.IndexSlice[pp_rows, [bench_pct_label]], na_rep=NA)
        .format("{:+.4f}", subset=pd.IndexSlice[gini_rows, [bench_pct_label]], na_rep=NA),
        hide_index=True,
        use_container_width=True,
    )

    def row_numbers(rows):
        return ", ".join(v.split(".")[0].strip() for v in bench_table.loc[rows, VAR])

    note = L("Column (C) shows the % change, or the change in percentage points (%p) for the "
             f"rates measured in % (rows {row_numbers(pp_rows)}).",
             f"(C) 열은 변화율(%)을 보여 주며, %로 측정되는 비율(행 {row_numbers(pp_rows)})은 "
             "%포인트(%p) 변화를 보여 줍니다.")
    if gini_rows.any():
        note += L(f" **Exception:** for the Gini coefficients (rows {row_numbers(gini_rows)}), "
                  "it shows the difference (B) − (A).",
                  f" **예외:** 지니계수(행 {row_numbers(gini_rows)})는 차이 (B) − (A)를 보여 줍니다.")
    st.caption(note)
    st.caption(L(
        "**Inequality** compares the three household types in each steady state; higher "
        "means more inequality. **Welfare** is an index with (A) = 100: (B) is 100 plus "
        "a consumption-equivalent gain, the % rise in (A)'s consumption, every year, that "
        "would make a household as happy as under (B). So its % change is that gain. "
        "**New equilibrium** compares the two steady states only: living in (B) rather "
        "than (A). **Accumulated, old to new equilibrium** counts the whole move instead: "
        "lifetime utility from year 0, when the economy still has (A)'s capital, through "
        f"the years of adjustment (summed to year {WELFARE_LAST_YEAR}, then held), "
        "discounted with β = 1/(1+r). S2's Welfare tab shows both year by year. All are "
        "valued with the current φ (item D1).",
        "**불평등**은 각 정상상태에서 세 가계 유형을 비교하며, 값이 클수록 불평등이 큽니다. "
        "**후생**은 (A) = 100인 지수입니다. (B)는 100에 소비 등가 이득, 즉 가계가 (B)에서와 "
        "똑같이 행복해지려면 (A)의 소비가 매년 몇 % 늘어나야 하는지를 더한 값이므로, 변화율이 "
        "곧 그 이득입니다. **새 균형**은 두 정상상태만 비교합니다. 즉 (A) 대신 (B)에서 사는 "
        "것입니다. **누적, 기존 균형에서 새 균형까지**는 이동 전체를 셉니다. 경제가 아직 (A)의 "
        "자본을 가진 0년 차부터 조정 기간 내내의 생애 효용을 β = 1/(1+r)로 할인하여 "
        f"합산합니다({WELFARE_LAST_YEAR}년 차까지 합산하고 그 뒤는 고정). S2의 후생 "
        "탭은 두 값을 해마다 보여 줍니다. 모두 현재의 φ(항목 D1)로 평가합니다."
    ))

    # One bar for every row of the table above, in the same order.
    bench_bar_vars = bench_table[VAR].str.strip().tolist()
    # Rounded so floating-point noise (e.g. -3e-14% when (B) equals (A)) draws no bar.
    bench_bar_heights = bench_pct_change.fillna(0.0).round(8).values + 0.0
    bench_bar_text = [(NA if pd.isna(v) else f"{v:+.2f}%") for v in bench_pct_change.values]
    fig_bench_bar = go.Figure(go.Bar(x=bench_bar_vars, y=bench_bar_heights,
                                      marker_color=["#2563eb" if v >= 0 else "#dc2626" for v in bench_bar_heights],
                                      text=bench_bar_text, textposition="outside"))
    fig_bench_bar.update_layout(title=L("% change from the benchmark scenario", "기준 시나리오 대비 변화율(%)"),
                                 yaxis_title=L("% change", "변화율(%)"), height=520, margin=dict(t=50, b=20))
    st.plotly_chart(fig_bench_bar, use_container_width=True)

    st.subheader(L("S2. Transition from Old to New Equilibrium", "S2. 기존 균형에서 새 균형으로의 이행"))
    st.write(L("Perfect-foresight transition path, imagining the "
               "economy starts with the benchmark's capital stocks and this new "
               "regime -- tax mix, composition, φ, θ_G, and household types -- is put permanently in "
               "place at year 0. **G/Y specifically respects the Duration control "
               "(item C2)**: Permanent means it jumps to A1 + C1 and stays; Temporary means it "
               f"is A1 + C1 for the chosen number of years and then returns to A1's "
               f"{s_G_new_pct:.1f}% (everything else stays at current settings). "
               "Every chart shows **levels, in the same units as S1's table**. In each "
               "chart the dotted gray line is the benchmark level (column A) and the dashed "
               "line is the level the path settles at in the new equilibrium.",
               "완전예견 이행경로입니다. 경제가 기준 경제의 자본스톡에서 출발하고, 새로운 체제(세수 "
               "구성, 지출 구성, φ, θ_G, 가계 유형)가 0년 차에 영구적으로 도입된다고 가정합니다. "
               "**G/Y만은 지속 기간 설정(항목 C2)을 따릅니다.** 영구이면 A1 + C1로 뛰어올라 그대로 "
               "머물고, 일시이면 정한 연수 동안 A1 + C1이었다가 A1의 "
               f"{s_G_new_pct:.1f}%로 돌아갑니다(다른 설정은 현재 설정 그대로). 모든 그래프는 "
               "**S1의 표와 같은 단위의 수준**을 보여 줍니다. 각 그래프에서 회색 점선은 기준 경제의 "
               "수준((A) 열), 파선은 경로가 새 균형에서 도달하는 수준입니다."))
    try:
        cumulative_path = regime_transition_path(ss_benchmark, ss_current, ss_reverted=ss_reverted,
                                                  permanent=permanent, duration_years=duration_years,
                                                  T_sim=200)
        # Exact levels along the path; a path that starts too far from its steady state
        # (e.g. a large jump in θ_G) can leave a year's exact equations with no solution.
        cumulative_perf = household_outcomes(ss_current if permanent else ss_reverted,
                                             cumulative_path.state)
    except Exception as exc:  # noqa: BLE001
        cumulative_path = None
        # The same failure as Section S3's path is explained once, at the top of the page.
        st.error(L("Could not compute the cumulative transition path: ", "누적 이행경로를 계산할 수 없습니다: ") +
                 (f"{exc} " + L("The reason is explained at the top of the page.",
                                "이유는 페이지 맨 위에 설명되어 있습니다.")
                  if path_error and str(exc) == path_error else explain_failure(str(exc))))

if not benchmark_error and cumulative_path is not None:
    regime_note(cumulative_path, L("Section S2's path", "S2의 경로"))
    cp = cumulative_path
    ss_end = ss_current if permanent else ss_reverted  # the equilibrium the path settles at
    # Exact levels along the path (taxes, R, incomes, inequality, welfare).
    perf = cumulative_perf
    perf_bench = household_outcomes(ss_benchmark, np.zeros((7, 1)))
    perf_bad = ~np.isfinite(perf["Y"]) | ~np.isfinite(perf["income_H"]) | ~np.isfinite(perf["CL"])
    perf_warning = L(
        f"In {int(perf_bad.sum())} year(s) of the transition (from year "
        f"{int(np.argmax(perf_bad))}) the model's exact equations have no solution: "
        "the economy starts so far from its new steady state (for example, with far "
        "more capital than it needs) that some household would have to work negative "
        "hours. Those years are left blank and welfare cannot be computed.\n\n"
        "**Why this fails, in economic terms.** The path is computed by approximating "
        "the economy around its new steady state, which is accurate for small changes. "
        "Here the economy starts far from that steady state, so the approximate path "
        "gives high-income households so much consumption relative to their after-tax "
        "wage, or leaves middle- or low-income households so little, that the exact "
        "labor-leisure condition θ_L·(C + φ·Gᶜ)/(1 − N) = after-tax wage/(1+τᶜ) would need "
        "negative hours. In reality households would adjust gradually, but this "
        "approximation cannot follow them that far from the steady state.\n\n"
        "**What to change.** Make the policy change smaller: a smaller C1, or current "
        "settings closer to the benchmark.",
        f"이행과정 중 {int(perf_bad.sum())}개 연도({int(np.argmax(perf_bad))}년 차부터)에서 "
        "모형의 정확한 방정식에 해가 없습니다. 경제가 새 정상상태에서 너무 멀리 떨어져 "
        "출발하여(예: 필요한 것보다 훨씬 많은 자본) 어떤 가계는 음의 노동시간을 일해야 합니다. "
        "그 연도는 비워 두며 후생을 계산할 수 없습니다.\n\n"
        "**경제학적으로 실패하는 이유.** 경로는 새 정상상태 주위에서 경제를 근사하여 "
        "계산하며, 이 근사는 작은 변화에서 정확합니다. 여기서는 경제가 그 정상상태에서 멀리 "
        "떨어져 출발하므로, 근사 경로가 고소득 가계에게 세후 임금에 비해 너무 많은 소비를 "
        "주거나 중간소득이나 저소득 가계에게 너무 적게 남겨서, 정확한 노동-여가 조건 "
        "θ_L·(C + φ·Gᶜ)/(1 − N) = 세후 임금/(1+τᶜ)이 음의 노동시간을 요구합니다. 현실의 가계는 "
        "점진적으로 조정하겠지만, 이 근사는 정상상태에서 그렇게 멀리까지 따라가지 못합니다.\n\n"
        "**바꿀 것.** 정책 변화를 줄이세요. C1을 줄이거나 현재 설정을 기준 경제에 더 가깝게 "
        "하세요.")
    if perf_bad.any():
        st.warning(perf_warning)

    def from_bench(dev, bench_level):
        """Levels along the path from % (log) deviations from the benchmark level."""
        return bench_level * np.exp(np.asarray(dev, dtype=float) / 100.0)

    b, e = ss_benchmark, ss_end
    R_bench = b.theta_K * b.Y / b.K
    TN, MN = L("₩ trillion", "조 원"), L("₩ million", "백만 원")
    WY = L("₩ million per full year of work", "백만 원, 1년 전부 일할 때")
    habit_note = "" if habit == 0 else L(
        f" **With consumption habit (η = {habit:.2f}, item D7)** high-income households are used "
        "to last year's consumption, so consumption jumps less at year 0 and then keeps "
        "adjusting. Output still jumps, because hours respond at once, so investment takes "
        "the rest of the jump. The dashed lines are the same as without habit.",
        f" **소비 습관이 있으면(η = {habit:.2f}, 항목 D7)** 고소득 가계는 작년 소비에 익숙해져 있으므로 "
        "소비가 0년 차에 덜 뛰고 그 뒤 계속 조정됩니다. 노동시간은 즉시 반응하므로 산출량은 여전히 "
        "뛰고, 나머지 변화는 투자가 떠안습니다. 파선은 습관이 없을 때와 같습니다.")
    s1b_tabs = {
        L("Commodity market", "생산물시장"): (
            [(L(f"Output Y ({TN})", f"산출량 Y ({TN})"), from_bench(cp.Y, b.Y), "#2563eb", b.Y),
             (L(f"Consumption C ({TN})", f"소비 C ({TN})"), from_bench(cp.C, b.C), "#16a34a", b.C),
             (L(f"Investment I ({TN})", f"투자 I ({TN})"), from_bench(cp.I, b.I), "#f59e0b", b.I),
             (L("Government spending share G/Y (%)", "정부지출 비중 G/Y (%)"), perf["G"] / perf["Y"] * 100,
              "#7c3aed", b.G / b.Y * 100)],
            L("Here the \"shock\" is the *entire* gap between the benchmark and the "
              "Control Panel's current settings, not a single isolated policy lever. "
              "G/Y is government spending as a share of output in each year: it "
              "moves with both the spending path and output.",
              "여기서 \"충격\"은 하나의 정책 수단이 아니라 기준 경제와 제어판의 현재 설정 사이의 "
              "*차이 전체*입니다. G/Y는 매년 산출량 대비 정부지출의 비중으로, 지출 경로와 산출량에 "
              "따라 함께 움직입니다.") + habit_note),
        L("Capital market", "자본시장"): (
            [(L(f"Private capital K ({TN})", f"민간자본 K ({TN})"), from_bench(cp.K, b.K), "#2563eb", b.K),
             (L(f"Public capital Kᴳ ({TN})", f"공공자본 Kᴳ ({TN})"), from_bench(cp.KG, b.KG), "#16a34a", b.KG),
             (L("Real interest rate r (%)", "실질이자율 r (%)"), (e.r + cp.r_bp / 10000.0) * 100,
              "#7c3aed", b.r * 100),
             (L("Rental rate of capital R (%)", "자본 임대료율 R (%)"), perf["R"] * 100, "#f59e0b",
              R_bench * 100)],
            L("Watch how far and how fast private (and, if θ_G>0, public) "
              "capital has to move to reach the new regime's steady state. "
              "**r is fixed only in steady state**: there 1 + r = 1/β, so every "
              "steady state (the benchmark, the current settings, the end of "
              "the path) has the same r. **Along the path r is the market "
              "return** and moves: the Euler equation sets "
              "rₜ = (1−τᵏₜ₊₁)·Rₜ₊₁ − δ, the after-tax return on capital "
              "next year. At year 0 capital is stuck at its old level while "
              "hours jump, so R, and with it r, jumps; as capital adjusts, r "
              "returns to the benchmark's. R need not return: in steady state "
              "(1−τᵏ)R = r + δ, so R moves with the capital-tax rate. R comes "
              "from the model's exact equations along the path.",
              "새 체제의 정상상태에 이르기 위해 민간자본(θ_G>0이면 공공자본도)이 얼마나 멀리, "
              "얼마나 빨리 움직여야 하는지 살펴보세요. **r은 정상상태에서만 고정됩니다.** 정상상태에서는 "
              "1 + r = 1/β이므로 모든 정상상태(기준 경제, 현재 설정, 경로의 끝)의 r이 같습니다. "
              "**경로를 따라 r은 시장 수익률이며** 움직입니다. 오일러 방정식에 따라 "
              "rₜ = (1−τᵏₜ₊₁)·Rₜ₊₁ − δ, 즉 다음 해 자본의 세후 수익률입니다. 0년 차에는 자본이 기존 "
              "수준에 묶여 있는데 노동시간이 뛰므로 R과 r이 뜁니다. 자본이 조정되면서 r은 기준 경제의 "
              "값으로 돌아갑니다. R은 돌아갈 필요가 없습니다. 정상상태에서 (1−τᵏ)R = r + δ이므로 R은 "
              "자본소득세율과 함께 움직입니다. R은 경로를 따라 모형의 정확한 방정식에서 구합니다.")),
        L("Labor market", "노동시장"): (
            [(L("Total Hours N (% of time)", "총노동시간 N (시간 대비 %)"), from_bench(cp.N, b.N * 100),
              "#2563eb", b.N * 100),
             (L(f"Average wage w ({WY})", f"평균 임금 w ({WY})"), from_bench(cp.W, b.w * PP), "#dc2626",
              b.w * PP),
             (L(f"Wage, high income wᴴ ({WY})", f"임금, 고소득 가계 wᴴ ({WY})"), from_bench(cp.WH, b.wH * PP),
              "#0d9488", b.wH * PP),
             (L(f"Wage, middle income wᴹ ({WY})", f"임금, 중간소득 가계 wᴹ ({WY})"), from_bench(cp.WM, b.wM * PP),
              "#7c3aed", b.wM * PP),
             (L(f"Wage, low income wᴸ ({WY})", f"임금, 저소득 가계 wᴸ ({WY})"), from_bench(cp.WL, b.wL * PP),
              "#db2777", b.wL * PP),
             (L(f"Labor productivity Y/N ({WY})", f"노동생산성 Y/N ({WY})"),
              from_bench(cp.Y - cp.N, b.Y / b.N * PP), "#16a34a", b.Y / b.N * PP)],
            L("Labor and wages jump immediately to reflect the new regime's prices; only "
              "capital is predetermined and adjusts gradually. Labor productivity rises when "
              "capital per hour rises -- private capital K through saving, public capital Kᴳ "
              "through public investment. Each type's wage is the value of its marginal "
              "product: high- and middle-income households are two skill types in the "
              "primary market, so the skill premium wᴴ/wᴹ falls when high-income households "
              "work more relative to middle-income ones; low-income households work in a "
              "separate secondary market, so wᴸ falls when they work more. The average wage "
              "is the labor share of labor productivity, w = θ_N·Y/N.",
              "노동과 임금은 새 체제의 가격을 반영하여 즉시 뜁니다. 자본만 미리 정해져 있어 "
              "점진적으로 조정됩니다. 시간당 자본이 늘면 노동생산성이 오릅니다. 민간자본 K는 저축을 "
              "통해, 공공자본 Kᴳ는 공공투자를 통해 늘어납니다. 각 유형의 임금은 그 한계생산의 "
              "가치입니다. 고소득과 중간소득 가계는 1차 노동시장의 두 숙련 유형이므로, 고소득 가계가 "
              "중간소득 가계에 비해 더 많이 일하면 숙련 프리미엄 wᴴ/wᴹ가 내려갑니다. 저소득 가계는 "
              "분리된 2차 노동시장에서 일하므로, 이들이 더 많이 일하면 wᴸ가 내려갑니다. 평균 임금은 "
              "노동생산성 중 노동소득분배율만큼, w = θ_N·Y/N입니다.")),
        L("Gov't expenditure", "정부지출"): (
            [(L(f"Government spending G (total, {TN})", f"정부지출 G (합계, {TN})"), perf["G"], "#6b7280", b.G),
             (L(f"Public investment Iᴳ ({TN})", f"공공투자 Iᴳ ({TN})"), perf["IG"], "#2563eb", b.IG),
             (L(f"In-kind transfer Gᶜ ({TN})", f"현물이전 Gᶜ ({TN})"), perf["GC"], "#16a34a", b.GC),
             (L(f"Cash transfer Gᵀ ({TN})", f"현금이전 Gᵀ ({TN})"), perf["GT"], "#db2777", b.GT)],
            L("Each part of G moves to its level in the new equilibrium; a "
              "temporary change (item C2) moves each part by its own amount "
              "(item C3) for the chosen years.",
              "G의 각 부분은 새 균형의 수준으로 이동합니다. 일시적 변화(항목 C2)는 정한 연수 동안 "
              "각 부분을 그 부분의 변화폭(항목 C3)만큼 움직입니다.")),
        L("Gov't revenue", "정부수입"): (
            [(L(f"Government revenue (total, {TN})", f"정부수입 (합계, {TN})"), government_revenue(perf),
              "#6b7280", government_revenue(perf_bench)[0]),
             (L("Capital-tax rate τᵏ (%)", "자본소득세율 τᵏ (%)"), perf["tau_k"] * 100, "#f59e0b",
              b.tau_k * 100),
             (L("Labor-tax rate, high income τⁿ (%)", "노동소득세율, 고소득 가계 τⁿ (%)"),
              perf["tau_n"] * 100, "#2563eb", b.tau_n * 100),
             (L("Labor-tax rate, middle income τⁿᴹ = h·τⁿ (%)", "노동소득세율, 중간소득 가계 τⁿᴹ = h·τⁿ (%)"),
              perf["tau_nM"] * 100, "#7c3aed", b.htm_share * b.tau_n * 100),
             (L("Labor-tax rate, low income τⁿᴸ = hᴸ·τⁿ (%)", "노동소득세율, 저소득 가계 τⁿᴸ = hᴸ·τⁿ (%)"),
              perf["tau_nL"] * 100, "#db2777", b.htm_share_L * b.tau_n * 100),
             (L("Consumption-tax rate τᶜ (%)", "소비세율 τᶜ (%)"), perf["tau_c"] * 100, "#16a34a",
              b.tau_c * 100),
             (L(f"Lump-sum tax per person T ({MN})", f"1인당 정액세 T ({MN})"), perf["T"] * PP, "#db2777",
              perf_bench["T"][0] * PP)],
            L("Tax rates and the lump-sum tax T adjust every year so each tax raises its "
              "share of G (item B), so total revenue, τᵏ·RK + τⁿ·(high-income wages) + "
              "h·τⁿ·(middle-income wages) + hᴸ·τⁿ·(low-income wages) + τᶜ·C + T, equals "
              "government spending G every year (a balanced budget). The rates come "
              "from the model's exact equations along the path.",
              "세율과 정액세 T는 각 세금이 G 중 자기 몫(항목 B)을 거두도록 매년 조정되므로, 총세수 "
              "τᵏ·RK + τⁿ·(고소득 가계의 임금) + h·τⁿ·(중간소득 가계의 임금) + hᴸ·τⁿ·(저소득 가계의 "
              "임금) + τᶜ·C + T가 매년 정부지출 G와 같습니다(균형예산). 세율은 "
              "경로를 따라 모형의 정확한 방정식에서 구합니다.")),
    }

    # Household types: one column per type, rows consumption and hours, per person and
    # group total.
    type_specs = {}
    for i, name, color in TYPE_INFO:
        C_i = from_bench(getattr(cp, "C" + i), getattr(b, "C" + i) * PP)
        N_i = from_bench(getattr(cp, "N" + i), getattr(b, "N" + i) * 100)
        sh_b, sh_e = dict(zip(("H", "M", "L"), b.shares))[i], dict(zip(("H", "M", "L"), e.shares))[i]
        s = SUP[i]
        type_specs[i] = [
            (L(f"{name}: consumption C{s} (per person, {MN})", f"{name}: 소비 C{s} (1인당, {MN})"),
             C_i, color, getattr(b, "C" + i) * PP),
            (L(f"{name}: consumption λ{s}·C{s} (group total, {TN})", f"{name}: 소비 λ{s}·C{s} (집단 합계, {TN})"),
             sh_e * C_i / PP, color, sh_b * getattr(b, "C" + i)),
            (L(f"{name}: hours N{s} (% of time, per person)", f"{name}: 노동시간 N{s} (시간 대비 %, 1인당)"),
             N_i, color, getattr(b, "N" + i) * 100),
            (L(f"{name}: hours λ{s}·N{s} (% of time, group total)",
               f"{name}: 노동시간 λ{s}·N{s} (시간 대비 %, 집단 합계)"),
             sh_e * N_i, color, sh_b * getattr(b, "N" + i) * 100)]
    s1b_tabs[L("Household types", "가계 유형")] = (
        [spec for row in zip(*type_specs.values()) for spec in row],
        L("High-income households (left), middle-income (middle) and low-income (right). "
          "Per person is one household of the type; group total is the type's part of the "
          "economy's total, e.g. λᴴ·Cᴴ. The three group totals add up to the economy's total: "
          "λᴴ·Cᴴ + λᴹ·Cᴹ + λᴸ·Cᴸ = C, and likewise for hours, so group totals of hours are in "
          "the same unit as N, % of time, and add up to N, not to 100.",
          "고소득 가계(왼쪽), 중간소득 가계(가운데), 저소득 가계(오른쪽)입니다. 1인당은 해당 "
          "유형의 한 가계이고, 집단 합계는 경제 전체 중 그 유형의 몫입니다(예: λᴴ·Cᴴ). 세 유형의 "
          "집단 합계를 더하면 경제 전체가 됩니다: λᴴ·Cᴴ + λᴹ·Cᴹ + λᴸ·Cᴸ = C이며 노동시간도 "
          "마찬가지이므로, 노동시간의 집단 합계는 N과 같은 단위(시간 대비 %)이고, 더하면 100이 "
          "아니라 N이 됩니다."),
        3)

    years_to_show = st.slider(L("Years to display", "표시할 연수"), 5, 100, dflt("years_to_show_cumulative", 50),
                              5, key=wkey("years_to_show_cumulative"))
    yrs = cp.years[:years_to_show]
    m, mb = market_incomes(perf), market_incomes(perf_bench)
    income_specs = {"H": [], "M": [], "L": []}
    for i, name, color in TYPE_INFO:
        s = SUP[i]
        income_specs[i] = [
            (L(f"{name}: labor income w{s}N{s} ({MN})", f"{name}: 노동소득 w{s}N{s} ({MN})"),
             perf["labor_" + i] * PP, color, perf_bench["labor_" + i][0] * PP),
            (L(f"{name}: market income ({MN})", f"{name}: 시장소득 ({MN})"),
             m[i] * PP, color, mb[i][0] * PP),
            (L(f"{name}: disposable income y{s} ({MN})", f"{name}: 가처분소득 y{s} ({MN})"),
             perf["income_" + i] * PP, color, perf_bench["income_" + i][0] * PP)]
    s1b_tabs[L("Household's Income", "가계소득")] = (
        [spec for row in zip(*income_specs.values()) for spec in row]
        + [(L(f"Labor income, total wN ({TN})", f"노동소득 합계 wN ({TN})"), perf["labor"], "#2563eb",
            perf_bench["labor"][0]),
           (L(f"Capital income per high-income household RKᴴ ({MN})", f"고소득 가계 1인당 자본소득 RKᴴ ({MN})"),
            perf["capital_H"] * PP, "#0d9488", perf_bench["capital_H"][0] * PP),
           (L(f"Capital income per middle-income household RKᴹ ({MN})", f"중간소득 가계 1인당 자본소득 RKᴹ ({MN})"),
            perf["capital_M"] * PP, "#7c3aed", perf_bench["capital_M"][0] * PP)],
        L("Per person, in ₩ million: high-income households (left), middle-income (middle) "
          "and low-income (right). Labor income is the wage times hours; capital income is "
          "the rental rate times the capital stock. High- and middle-income households own "
          "the capital: middle-income households the share k (item D3), so each owns "
          "Kᴹ = k·K/λᴹ, and high-income households the rest, Kᴴ = (1−k)·K/λᴴ. **Market income** "
          "is labor plus capital income before taxes and without cash transfer. "
          "**Disposable income** is what each household can spend, the right-hand side of "
          "its budget constraint: for high-income households, labor income after the labor "
          "tax τⁿ plus capital income after the capital tax τᵏ; for middle-income "
          "households, wage income after the labor tax h·τⁿ plus capital income after the "
          "capital tax plus their part of the cash transfer; for low-income households, "
          "wage income after the labor tax hᴸ·τⁿ plus the rest of the cash transfer. All are net of "
          "the lump-sum tax T, the same for everyone, and all pay the consumption tax on what "
          "they consume. Capital owners also pay their share of investment out of it. These come from the model's exact equations along the path.",
          "1인당 금액(백만 원)이며, 고소득 가계(왼쪽), 중간소득 가계(가운데), 저소득 가계(오른쪽)"
          "입니다. 노동소득은 임금 곱하기 노동시간이고, 자본소득은 임대료율 곱하기 자본스톡입니다. "
"자본은 고소득과 중간소득 가계가 소유합니다. 중간소득 가계는 지분 k(항목 D3)를 가지므로 "
          "하나가 Kᴹ = k·K/λᴹ를, 고소득 가계는 나머지를 가지므로 하나가 Kᴴ = (1−k)·K/λᴴ를 "
          "소유합니다. **시장소득**은 세전, 현금이전 제외의 노동소득과 자본소득의 "
          "합입니다. **가처분소득**은 각 가계가 쓸 수 있는 금액, 즉 예산제약식의 우변입니다. "
          "고소득 가계는 노동소득세 τⁿ를 뺀 노동소득과 자본소득세 τᵏ를 뺀 자본소득의 합, 중간소득 "
          "가계는 노동소득세 h·τⁿ를 뺀 임금소득과 자본소득세를 뺀 자본소득의 합, 중간소득 가계는 여기에 현금이전 중 자기 몫을 더합니다. 저소득 가계는 노동소득세 hᴸ·τⁿ를 뺀 "
          "임금소득과 나머지 현금이전의 합입니다. 모두 모두에게 같은 정액세 T를 뺀 값이며, 소비하는 부분에 소비세를 "
          "냅니다. 자본 소유자는 여기서 투자 중 자기 몫도 냅니다. 이 값들은 경로를 따라 모형의 "
          "정확한 방정식에서 구합니다."),
        3)

    y_inc = {i: perf["income_" + i] for i in ("H", "M", "L")}
    yb_inc = {i: perf_bench["income_" + i] for i in ("H", "M", "L")}
    s1b_tabs[L("Inequality", "불평등")] = (
        [(L("Gini coefficient of market income", "시장소득 지니계수"), gini_of(perf, "market"),
          "#f59e0b", gini_of(perf_bench, "market")[0]),
         (L("Gini coefficient of disposable income", "가처분소득 지니계수"), gini_of(perf, "disposable"),
          "#dc2626", gini_of(perf_bench, "disposable")[0]),
         (L("Disposable income ratio yᴴ/yᴸ (per person)", "가처분소득 비율 yᴴ/yᴸ (1인당)"),
          y_inc["H"] / y_inc["L"], "#0d9488", yb_inc["H"][0] / yb_inc["L"][0]),
         (L("Disposable income ratio yᴹ/yᴸ (per person)", "가처분소득 비율 yᴹ/yᴸ (1인당)"),
          y_inc["M"] / y_inc["L"], "#7c3aed", yb_inc["M"][0] / yb_inc["L"][0]),
         (L("Consumption ratio Cᴴ/Cᴸ (per person)", "소비 비율 Cᴴ/Cᴸ (1인당)"), perf["CH"] / perf["CL"],
          "#16a34a", perf_bench["CH"][0] / perf_bench["CL"][0]),
         (L("Consumption ratio Cᴹ/Cᴸ (per person)", "소비 비율 Cᴹ/Cᴸ (1인당)"), perf["CM"] / perf["CL"],
          "#16a34a", perf_bench["CM"][0] / perf_bench["CL"][0]),
         (L("Skill premium wᴴ/wᴹ", "숙련 프리미엄 wᴴ/wᴹ"), perf["wH"] / perf["wM"], "#2563eb",
          perf_bench["wH"][0] / perf_bench["wM"][0]),
         (L("Wage ratio wᴹ/wᴸ (primary vs secondary market)", "임금 비율 wᴹ/wᴸ (1차 대 2차 노동시장)"),
          perf["wM"] / perf["wL"], "#6b7280", perf_bench["wM"][0] / perf_bench["wL"][0])],
        L("Ways to measure inequality among the three household types; higher means more "
          "inequality. The ratios compare an average household of one type with an average "
          "low-income household (2 means twice as much). The Gini coefficient runs from 0 "
          "(equal) to 1; with groups it is Σᵢ Σⱼ λᵢλⱼ·|yᵢ − yⱼ| / (2 × average income), so it also "
          "depends on the groups' sizes, and it ignores inequality within each group. "
          "Comparing the Gini of market income (before taxes and cash transfer) with that of "
          "disposable income shows how much taxes and transfers reduce inequality. "
          "High-income households' disposable income includes what they save, so the "
          "consumption ratios are often a better guide to living standards. The wage ratios "
          "show the two labor markets: the skill premium wᴴ/wᴹ within the primary market, and "
          "the gap wᴹ/wᴸ between the primary and the secondary market.",
          "세 가계 유형 사이의 불평등을 재는 방법들이며, 값이 클수록 불평등이 큽니다. 비율은 한 "
          "유형의 평균적인 가계와 평균적인 저소득 가계를 비교합니다(2는 두 배). 지니계수는 0(완전 "
          "평등)에서 1 사이이며, 집단으로 나누면 Σᵢ Σⱼ λᵢλⱼ·|yᵢ − yⱼ| / (2 × 평균 소득)이므로 집단의 "
          "크기에도 달려 있고, 집단 내 불평등은 무시합니다. 시장소득(세금과 현금이전 이전)의 "
          "지니계수와 가처분소득의 지니계수를 비교하면 세금과 이전이 불평등을 얼마나 줄이는지 알 수 "
          "있습니다. 고소득 가계의 가처분소득에는 저축하는 부분도 포함되므로, 생활수준을 보는 데는 "
          "소비 비율이 더 나은 경우가 많습니다. 임금 비율은 두 노동시장을 보여 줍니다. 숙련 프리미엄 "
          "wᴴ/wᴹ는 1차 노동시장 안의 격차, wᴹ/wᴸ는 1차와 2차 노동시장 사이의 격차입니다."))

    beta_w = 1.0 / (1.0 + r_v)
    yearly = period_welfare_gains(perf_bench, perf, theta_L_bench, phi_v)
    gains_acc = welfare_gains(perf_bench, perf, beta_w, theta_L_bench, phi_v)
    # Accumulated through year t: the discounted average of utility over years 0..t,
    # as a consumption-equivalent gain. It approaches the lifetime value gains_acc,
    # which is appended as the last element so the dashed line sits at it.
    disc = beta_w ** np.arange(WELFARE_LAST_YEAR)
    acc = consumption_equivalent(
        perf_bench,
        {i: np.cumsum(disc * type_utility(perf, i, theta_L_bench, phi_v)[:WELFARE_LAST_YEAR])
            / np.cumsum(disc)
         for i in ("H", "M", "L")},
        perf["shares"], theta_L_bench, phi_v)
    s1b_tabs[L("Welfare", "후생")] = (
        [spec for label, k, color in WELFARE_TYPES for spec in (
            (f"{label[:1].upper() + label[1:]}: " + L("each year (A = 100)", "매년 (A = 100)"),
             100.0 + yearly[k], color, 100.0),
            (f"{label[:1].upper() + label[1:]}: " + L("accumulated (A = 100)", "누적 (A = 100)"),
             100.0 + np.append(acc[k], gains_acc[k]), color, 100.0))],
        L("Welfare as an index with the benchmark = 100, as in S1's table: 100 plus the % "
          "rise in the benchmark's consumption that would make a household exactly as happy, "
          "counting own consumption, in-kind transfer and leisure through utility "
          "ln(C + φGᶜ) + θ_L·ln(1 − N). **Each year** (left) values that year alone; its "
          "dashed line is the **new equilibrium** (S1's new-equilibrium value). **Accumulated** (right) values years 0 to the year on the axis "
          "together, discounted with β = 1/(1+r): the same gain every year that would add up "
          "to the same utility. Its dashed line is the whole move, years of adjustment "
          "included (S1's accumulated value): ",
          "S1의 표와 마찬가지로 기준 경제 = 100인 후생지수입니다. 100에, 가계가 똑같이 행복해지려면 "
          "기준 경제의 소비가 몇 % 늘어나야 하는지를 더한 값이며, 효용 ln(C + φGᶜ) + θ_L·ln(1 − N)을 "
          "통해 자신의 소비, 현물이전, 여가를 모두 셉니다. **매년**(왼쪽)은 그해만 평가하며, 파선은 "
          "**새 균형**(S1의 새 균형 값)입니다. **누적**(오른쪽)은 0년 차부터 가로축의 연도까지를 "
          "β = 1/(1+r)로 할인하여 함께 평가합니다. 즉 같은 효용이 되도록 매년 똑같이 주어지는 "
          "이득입니다. 파선은 조정 기간을 포함한 이동 전체(S1의 누적 값)입니다: ")
        + ", ".join(f"{label} {100 + gains_acc[k]:.2f}" if KO else f"{100 + gains_acc[k]:.2f} {label}"
                    for label, k, _ in WELFARE_TYPES)
        + L(". Both the benchmark and the policy are valued with the current φ (item D1).",
            ". 기준 경제와 정책 모두 현재의 φ(항목 D1)로 평가합니다.")
        + ("" if habit == 0 else L(
            " With consumption habit (item D7), high-income households' utility along the path "
            "also depends on last year's consumption (Appendix A.12).",
            " 소비 습관이 있으면(항목 D7) 경로에서 고소득 가계의 효용은 작년 소비에도 달려 "
            "있습니다(부록 A.12).")))
    for tab, (tab_name, spec) in zip(st.tabs(list(s1b_tabs)), s1b_tabs.items()):
        series, caption = spec[0], spec[1]
        cols = spec[2] if len(spec) > 2 else 2
        with tab:
            st.plotly_chart(level_panels(series, yrs, cols), use_container_width=True, key=f"s1b_{tab_name}")
            st.caption(caption)

# --------------------------------------------------------------------------
# S3. Multiplier effect of government spending in (A) the benchmark and (B) the
# current settings: in each, G/Y changes by item C1 and every other setting stays.
# (B) reuses ss_old/ss_new/path from the ΔG/Y experiment above.
# --------------------------------------------------------------------------

st.subheader(L("S3. Multiplier Effect of Government Spending", "S3. 정부지출의 승수효과"))
change_word = L("raising", "인상") if dG_pct > 0 else L("cutting", "삭감")
duration_text = (L("permanently", "영구적으로") if permanent
                 else L(f"for {duration_years} year(s) (item C2)", f"{duration_years}년 동안(항목 C2)"))
st.write(L(f"Simulates **{change_word} G/Y by {abs(dG_pct):.1f} percentage points (item C1), "
           f"{duration_text}**, split {dX_pct[0]:+.2f}, {dX_pct[1]:+.2f} and {dX_pct[2]:+.2f} "
           "percentage points across public investment, in-kind transfer and cash transfer "
           "(item C3), in both of S1's economies, holding everything else fixed: in "
           f"**(A) the benchmark** G/Y goes from {BENCH_s_G_pct:.1f}% to "
           f"{BENCH_s_G_pct + dG_pct:.1f}%, and in **(B) the current settings** from "
           f"{s_G_new_pct:.1f}% to {s_G_new_pct + dG_pct:.1f}%. For each of S1's variables X, "
           r"the table gives the **multiplier** $\Delta X/\Delta G$, the change in X per dollar "
           "of the change in government spending, in each economy and the difference: "
           "**long-run** (the new steady state vs the starting one) and **on impact** (year 0, "
           "when the change starts and capital has not moved yet). The difference shows how the "
           "Control Panel's settings change the effect of spending. For a cut, ΔG is negative, so a "
           "positive multiplier means X falls with the cut. A small change (about 1 point) "
           "measures the effect of a marginal dollar at each economy's current size of "
           "government; a larger one gives the average effect over the whole change. Variables "
           "keep S1's numbers and units, so rates, hours and other percentages change in "
           "percentage points per unit of G.",
           f"S1의 두 경제 모두에서 다른 모든 것을 고정한 채 **G/Y를 {abs(dG_pct):.1f}%포인트(항목 C1) "
           f"{duration_text} {change_word}**하는 경우를 시뮬레이션합니다. 변화는 공공투자, 현물이전, "
           f"현금이전에 각각 {dX_pct[0]:+.2f}, {dX_pct[1]:+.2f}, {dX_pct[2]:+.2f}%포인트로 나뉩니다"
           f"(항목 C3). **(A) 기준 경제**에서 G/Y는 {BENCH_s_G_pct:.1f}%에서 "
           f"{BENCH_s_G_pct + dG_pct:.1f}%로, **(B) 현재 설정**에서는 {s_G_new_pct:.1f}%에서 "
           f"{s_G_new_pct + dG_pct:.1f}%로 바뀝니다. 표는 S1의 각 변수 X에 대해 **승수** "
           r"$\Delta X/\Delta G$, 즉 정부지출 변화 1원당 X의 변화를 각 경제와 그 차이로 보여 줍니다. "
           "**장기**(새 정상상태 대 출발 정상상태)와 **충격**(변화가 시작되어 자본이 아직 움직이지 "
           "않은 0년 차)입니다. 차이는 제어판의 설정이 지출의 효과를 어떻게 바꾸는지 보여 줍니다. "
           "삭감이면 ΔG가 음수이므로, 양의 승수는 삭감과 함께 X가 줄어든다는 뜻입니다. 작은 "
           "변화(약 1%포인트)는 각 경제의 현재 정부 규모에서 한계적인 1원의 효과를, 큰 변화는 변화 "
           "전체에 걸친 평균적인 효과를 잽니다. 변수는 S1의 수치와 단위를 그대로 쓰므로, 비율, "
           "노동시간 등 백분율 변수는 G 한 단위당 %포인트로 변합니다."))
if dG_pct == 0:
    st.info(L("Item C1 is 0, so G/Y does not change and there is nothing to divide by, so no "
              "multipliers are shown. Set C1 above or below 0 (and click ▶ Run) to compute them.",
              "항목 C1이 0이므로 G/Y가 변하지 않아 나눌 값이 없으며, 승수를 표시하지 않습니다. "
              "승수를 계산하려면 C1을 0보다 크거나 작게 설정하고 ▶ 실행을 누르세요."))


def spending_experiment(A, theta_G, s_G, f_IG, f_GC, f_GT, tax_mix, phi, lam_M, lam_L, htm, kM,
                        htmL, gtM, mw=0.0, n_emp=np.inf, habit=0.0):
    """S3's ΔG/Y experiment in one economy: G/Y from s_G changed by item C1. Returns
    (ss_old, ss_new, path); path is None when the saddle path cannot be solved."""
    f_new = changed_composition(s_G, f_IG, f_GC, f_GT)
    changed_tax_mix(s_G, tax_mix)  # item C4 must leave every tax's revenue non-negative
    try:
        e = run_experiment(theta_N=theta_N_v, theta_N2=theta_N2_bench, delta=delta_v, r=r_v,
                           A=A, theta_G=theta_G, s_G_old=s_G, s_G_new=s_G + dG_pct / 100.0,
                           f_IG=f_IG, f_GT=f_GT, theta_L=theta_L_bench, alpha_H=alpha_H_bench,
                           financing=tax_mix, permanent=permanent, duration_years=duration_years,
                           T_sim=200, f_GC=f_GC, phi=phi, lam_M=lam_M, lam_L=lam_L, f_new=f_new,
                           htm_share=htm, sigma=SIGMA, kshare_M=kM, htm_share_L=htmL,
                           gt_share_M=gtM, financing_change=dtax_mix_v, n_emp=n_emp,
                           wbar=mw * WL_REF, habit=habit)
        return e.ss_old, e.ss_new, e.path
    except RuntimeError:  # the saddle path only: the steady states are still fine
        kw = dict(A=A, theta_G=theta_G, tax_mix=tax_mix, phi=phi, lam_M=lam_M, lam_L=lam_L, htm=htm,
                  kM=kM, htmL=htmL, gtM=gtM, mw=mw, n_emp=n_emp)
        return (ss_policy(s_G=s_G, f=(f_IG, f_GC, f_GT), **kw),
                ss_policy(s_G=s_G + dG_pct / 100.0, f=f_new,
                          **dict(kw, tax_mix=changed_tax_mix(s_G, tax_mix))), None)


def year0_economy(ss0, ss1, pth):
    """The economy in year 0 of a ΔG/Y path, with S1's fields: capital and G from
    the path's state, everything else from that year's static equations, solved exactly."""
    base = ss1 if permanent else ss0  # the steady state the path is built around
    out = household_outcomes(base, pth.state[:, :1])
    k, kg = pth.state[0, 0], pth.state[5, 0]
    one = {key: out[key][0] for key in ("Y", "N", "w", "wH", "wM", "wL", "G", "IG", "GC", "GT",
                                        "tau_k", "tau_n", "tau_c", "CH", "CM", "CL", "NH", "NM", "NL")}
    lam_H, lam_M, lam_L = base.shares
    eco = SimpleNamespace(
        C=lam_H * one["CH"] + lam_M * one["CM"] + lam_L * one["CL"],
        I=ss0.I * np.exp(pth.I[0] / 100.0),  # pth.I is a % deviation from ss0
        K=base.K * np.exp(k), KG=base.KG * np.exp(kg), r=ss0.r + pth.r_bp[0] / 1e4,
        theta_K=base.theta_K, htm_share=base.htm_share, htm_share_L=base.htm_share_L,
        shares=base.shares, **one)
    return eco, out


def multipliers(ss0, ss1, pth):
    """S1-style rows and their long-run and impact ΔX/ΔG for one economy."""
    dG = ss1.G - ss0.G
    rows0 = equilibrium_rows(ss0, inequality=False)
    rows1 = equilibrium_rows(ss1, inequality=False)
    if pth is not None:
        eco0, out0 = year0_economy(ss0, ss1, pth)
        rows_imp = equilibrium_rows(eco0, out0, inequality=False)
    else:
        rows_imp = [(c, v, float("nan")) for c, v, _ in rows0]

    def per_dollar(x0, x):
        return (x - x0) / dG if abs(dG) > 1e-12 else float("nan")

    return (rows0, [per_dollar(x0, x1) for (_, _, x0), (_, _, x1) in zip(rows0, rows1)],
            [per_dollar(x0, x1) for (_, _, x0), (_, _, x1) in zip(rows0, rows_imp)])


try:
    exp_A = spending_experiment(A_bench, BENCH_theta_G, BENCH_s_G, BENCH_f_IG, BENCH_f_GC,
                                BENCH_f_GT, BENCH_tax_mix, BENCH_phi, BENCH_lam_M, BENCH_lam_L,
                                BENCH_htm, BENCH_kM, BENCH_htmL, BENCH_gtM, mw=BENCH_mw,
                                n_emp=BENCH_n, habit=BENCH_habit)
except Exception as exc:  # noqa: BLE001 -- the benchmark's own steady state is infeasible
    exp_A = None
    st.error(L("Could not compute the benchmark's multipliers: ", "기준 경제의 승수를 계산할 수 없습니다: ")
             + explain_failure(str(exc)))
rows_s3, lr_B, imp_B = multipliers(ss_old, ss_new, path)
if exp_A is not None:
    _, lr_A, imp_A = multipliers(*exp_A)
else:
    lr_A = imp_A = [float("nan")] * len(rows_s3)
missing = [name for name, pth in (("(A)", exp_A[2] if exp_A else None), ("(B)", path)) if pth is None]
if missing:
    st.info(L(f"Impact multipliers are unavailable for {' and '.join(missing)} at these settings "
              "(the transition path cannot be computed there; see the explanation at the top "
              "of the page) -- only long-run multipliers are shown there.",
              f"이 설정에서는 {', '.join(missing)}의 충격 승수를 구할 수 없습니다(이행경로를 계산할 수 "
              "없기 때문이며, 페이지 맨 위의 설명을 보세요). 장기 승수만 표시합니다."))

# Long-run and year-0 (impact) multipliers in (A) and (B), and their differences.
COL_A_LR, COL_B_LR, COL_D_LR = (L("(A)'s LR", "(A) 장기"), L("(B)'s LR", "(B) 장기"),
                                L("(B)-(A) in LR ME", "장기 승수 차이 (B)-(A)"))
COL_A_0, COL_B_0, COL_D_0 = (L("(A)'s Year0", "(A) 0년 차"), L("(B)'s Year0", "(B) 0년 차"),
                             L("(B)-(A) in Year0 ME", "0년 차 승수 차이 (B)-(A)"))
mult_cols = {
    COL_A_LR: lr_A, COL_B_LR: lr_B, COL_D_LR: [d - c for c, d in zip(lr_A, lr_B)],
    COL_A_0: imp_A, COL_B_0: imp_B, COL_D_0: [f - e for e, f in zip(imp_A, imp_B)],
}
VAR = L("Variable", "변수")
mult_table = pd.DataFrame({L("Category", "구분"): [cat for cat, _, _ in rows_s3], VAR: numbered(rows_s3),
                           **mult_cols})

if dG_pct != 0:
    st.markdown(L(
        "Columns: **(A)'s LR** long-run multiplier in (A) the benchmark · **(B)'s LR** "
        "long-run multiplier in (B) the current settings · **(B)-(A) in LR ME** their "
        "difference · **(A)'s Year0** impact (year-0) multiplier in (A) · **(B)'s Year0** "
        "impact multiplier in (B) · **(B)-(A) in Year0 ME** their difference. Every "
        "multiplier (ME, multiplier effect) is ΔX/ΔG.",
        "열: **(A) 장기** (A) 기준 경제의 장기 승수 · **(B) 장기** (B) 현재 설정의 장기 승수 · "
        "**장기 승수 차이 (B)-(A)** 그 차이 · **(A) 0년 차** (A)의 충격(0년 차) 승수 · **(B) 0년 차** "
        "(B)의 충격 승수 · **0년 차 승수 차이 (B)-(A)** 그 차이. 모든 승수는 ΔX/ΔG입니다."))
    st.dataframe(
        mult_table,
        hide_index=True,
        use_container_width=True,
        column_config={col: st.column_config.NumberColumn(format="%+.4f") for col in mult_cols},
    )
if not permanent:
    st.info(L(
        "**The change is temporary (item C2).** The long-run columns compare two "
        "steady states, so they show what a *permanent* change would do. With a temporary "
        f"change G/Y returns after {duration_years} year(s) and each economy ends back "
        "where it started, so its actual long-run change is zero. Only the impact columns "
        "reflect C2.",
        "**변화는 일시적입니다(항목 C2).** 장기 열은 두 정상상태를 비교하므로 *영구적인* 변화의 "
        f"효과를 보여 줍니다. 일시적 변화이면 G/Y가 {duration_years}년 뒤 돌아가고 각 경제는 출발점으로 "
        "되돌아가므로, 실제 장기 변화는 0입니다. 충격 열만 C2를 반영합니다."))
if dG_pct != 0:
    st.write(L(f"**Output multiplier ΔY/ΔG:** long-run {lr_A[0]:+.2f} in (A) and {lr_B[0]:+.2f} in "
               f"(B); on impact {imp_A[0]:+.2f} in (A) and {imp_B[0]:+.2f} in (B).",
               f"**산출량 승수 ΔY/ΔG:** 장기 (A) {lr_A[0]:+.2f}, (B) {lr_B[0]:+.2f}; "
               f"충격 (A) {imp_A[0]:+.2f}, (B) {imp_B[0]:+.2f}."))

# One group of bars for every row of the table above, in the same order. Rows in %
# (percentage points per unit of G) get their own chart, since on one axis their
# much larger numbers would flatten the other bars.
is_pp = mult_table[VAR].str.contains("%")
for rows, title, height in () if dG_pct == 0 else (
        (mult_table[~is_pp], L("Multipliers ΔX/ΔG: change in each variable per dollar of change in government spending",
                               "승수 ΔX/ΔG: 정부지출 변화 1원당 각 변수의 변화"), 560),
        (mult_table[is_pp], L("Rates and hours: percentage-point change per dollar of change in government spending",
                              "비율과 노동시간: 정부지출 변화 1원당 %포인트 변화"), 480)):
    fig_mult = go.Figure()
    for col, color in ((COL_A_LR, "#93c5fd"), (COL_B_LR, "#2563eb"),
                       (COL_A_0, "#fcd34d"), (COL_B_0, "#d97706")):
        fig_mult.add_trace(go.Bar(name=col, x=rows[VAR].str.strip(), y=rows[col], marker_color=color))
    fig_mult.add_hline(y=0, line_dash="dot", line_color="gray")
    fig_mult.update_layout(barmode="group", title=title,
                            yaxis_title="ΔX / ΔG", height=height, margin=dict(t=50, b=20))
    st.plotly_chart(fig_mult, use_container_width=True)

st.caption(L(
    "A multiplier above +1.00 for Output means a marginal dollar of government "
    "spending raises long-run output by more than a dollar. This can happen when "
    "public investment directly raises productivity (θ_G>0) and labor supply rises from "
    "the negative wealth effect of higher taxes. Below 0, the higher capital-, labor- "
    "and consumption-tax rates that pay for the spending depress work effort and capital "
    "formation by more than the spending's direct resource cost. Capital is fixed on impact, "
    "so its impact multiplier is zero, while investment's can be large: capital starts "
    "moving toward its new steady state (the accelerator), and in the long run investment "
    "only needs to sustain the new capital stock. Group totals of the three household types "
    "add up to the aggregate rows, e.g. λᴴ·ΔCᴴ + λᴹ·ΔCᴹ + λᴸ·ΔCᴸ = ΔC. Inequality and welfare, "
    "which have no natural per-dollar reading, are left out. For a cut in spending, "
    "read the same numbers the other way: a multiplier of +0.80 means each dollar cut "
    "lowers X by 0.80.",
    "산출량 승수가 +1.00보다 크면 한계적인 정부지출 1원이 장기 산출량을 1원보다 많이 늘린다는 "
    "뜻입니다. 이는 공공투자가 생산성을 직접 높이고(θ_G>0) 세금 인상의 음의 부의 효과로 "
    "노동공급이 늘 때 나타날 수 있습니다. 0보다 작으면, 지출을 조달하는 높은 자본소득세율, "
    "노동소득세율, 소비세율이 지출의 직접적인 자원 비용보다 더 크게 근로 의욕과 자본 형성을 "
    "위축시킨다는 뜻입니다. 자본은 충격 시점에 고정되어 있으므로 충격 승수가 0이지만, 투자의 충격 "
    "승수는 클 수 있습니다. 자본이 새 정상상태를 향해 움직이기 시작하고(가속도 원리), 장기에는 "
    "투자가 새 자본스톡을 유지하기만 하면 되기 때문입니다. 세 가계 유형의 집단 합계를 더하면 "
    "총량 행이 됩니다(예: λᴴ·ΔCᴴ + λᴹ·ΔCᴹ + λᴸ·ΔCᴸ = ΔC). 불평등과 후생은 1원당으로 읽을 자연스러운 "
    "방법이 없어 제외합니다. 지출 삭감이면 같은 수치를 반대로 읽으세요. 승수 +0.80은 삭감 1원마다 "
    "X가 0.80 줄어든다는 뜻입니다."))

# --------------------------------------------------------------------------
# Footer / methodology note
# --------------------------------------------------------------------------

st.divider()
METHOD_KO = """
- **정상상태/균형**은 정확하게 풉니다. 자본/산출량 비율, 공공자본/산출량 비율, 소비 비중, 세율의 대부분은
  닫힌 형태이며, 세 유형의 노동시간과 노동소득세율은 작은 뉴턴 반복으로 구합니다.
- **이행 동학**은 정상상태 주위의 표준적인 로그 선형화를 축약형 이행행렬의 고유값 분해로 푼
  것입니다(King-Plosser-Rebelo / Blanchard-Kahn 방법). 공공자본의 운동법칙은 민간자본/소비의
  안장경로와 분리되어 외생적인 지출 경로를 그대로 따릅니다. 소비 습관(항목 D7)이 있으면 고소득 가계의
  작년 소비가 상태변수로 추가됩니다.
- **기술**: Y = Ā·K^θK·(Kᴳ/K̄ᴳ)^θG·N₁^θ₁·N₂^θ₂ (θK + θ₁ + θ₂ = 1, 노동소득분배율 θ₁ + θ₂ = 0.58).
  1차 노동시장 N₁은 고소득과 중간소득 가계의 노동을 대체탄력성 σ = 1.4의 CES로 묶은 것이며
  (N₁ = [α(λᴴNᴴ)^ρ + (1−α)(λᴹNᴹ)^ρ]^(1/ρ), ρ = (σ−1)/σ), 2차 노동시장 N₂ = λᴸNᴸ는 저소득 가계의
  노동입니다. 따라서 세 유형의 임금 wᴴ, wᴹ, wᴸ는 각자의 한계생산으로 정해집니다.
- **보정**: 기본 기준 경제에서 노동시간이 시간의 3분의 1, wᴹ = ½·wᴴ, wᴸ = ½·wᴹ가 되도록 여가 가중치 θ_L,
  2차 노동시장의 몫 θ₂, 숙련 가중치 α를 정하고, C/Y = 50%가 되도록 실질이자율 r을 정하며, GDP가
  3,000조 원이 되도록 총요소생산성 Ā를 정합니다(Ā는 단위만 정하고 비율은 바꾸지 않음). 이 값들은 다른
  모든 설정에서 고정됩니다.
- **세수 구성(항목 B)**: 네 가지 세금이 함께 매년 총정부지출 G와 같은 세수를 거두며, 각 세금은
  그중 고정된 비중을 맡습니다(기본 기준 경제: 노동소득세 50%, 자본소득세 30%, 소비세 20%, 정액세 0%). 이를
  위해 세율이 해마다 조정됩니다. 임대소득 R·K에 대한 자본소득세 τᵏ는 저축(오일러) 한계에 (1-τᵏ)의
  조세비용을 부과합니다. 노동소득세는 고소득 가계의 노동-여가 한계에 (1-τⁿ), 중간소득 가계에는
  (1-h·τⁿ), 저소득 가계에는 (1-hᴸ·τⁿ)의 조세비용을 부과합니다(항목 B2, B3, 기본값 h = 50%, hᴸ = 20%).
  소비세는 노동-여가 한계에만 1/(1+τᶜ)의 조세비용을 부과합니다. 정액세 T는 모든 가계가 1인당 같은
  금액을 내므로 어떤 한계에도 조세비용을 부과하지 않고, 노동 외 소득만 줄입니다. 조세비용은 순세수가
  아니라 *한계*에 작용하므로 세수 구성만 바꾸어도 정상상태 전체가 달라집니다.
- **지출 구성(항목 A2)**: 총정부지출 G/Y는 공공투자 Iᴳ(Kᴳ로 축적되며 θ_G>0이면 생산성을 높임.
  Kᴳ는 기준 경제 공공자본의 약 절반인 고정된 기준량 K̄ᴳ에 대한 비율 (Kᴳ/K̄ᴳ)^θG로 생산에 들어가므로
  θ_G가 높을수록 산출량이 늘고, θ_G>0이면 Iᴳ의 비중이 양수여야 함), 현물이전 Gᶜ(정부소비이며 가계는
  C+φ·Gᶜ를 통해 평가), 현금이전 Gᵀ(저소득 가계에, 그리고 항목 A3의 비중(기본값 20%)만큼 중간소득 가계에 지급되는 이전)로 나뉩니다. 세 비중은 백분율로
  입력하며, 합이 100%가 아니면 비례적으로 조정됩니다. Iᴳ와 Gᶜ는 산출량을 사용하고(Y=C+I+Iᴳ+Gᶜ), Gᵀ는
  소득을 가계로 옮길 뿐입니다.
- **가계 유형(항목 D2a와 D2b)**: 고소득 가계(비중 λᴴ = 1 − λᴹ − λᴸ; 자본의 나머지 소유, 저축 결정, 자본소득세와
  τⁿ의 노동소득세, 현금이전 없음), 중간소득 가계(λᴹ; 자본의 고정 지분(항목 D3, 기본값 30%)을 수동적으로
  보유하여 순배당을 받음, 스스로 저축하지 않음, 자본소득세와 h·τⁿ의 노동소득세, 현금이전 중 항목 A3의 몫),
  저소득 가계(λᴸ; 자본 없음, 저축 없음, hᴸ·τⁿ의 노동소득세, 현금이전 Gᵀ의 나머지)입니다. 모두 소비세와 정액세를
  내고 Gᶜ의 혜택을 받습니다. 이행경로는 정상상태 주위에서 *수치적으로* 선형화합니다.
- **저소득 노동시장(항목 D5와 D6)**: 기본값은 경쟁 시장입니다(wᴸ = 노동의 한계생산물). 고용주가 n < ∞명이면
  (항목 D6, ⚙ 기준 경제에서 설정) 임금이 한계생산물보다 낮게 정해지고(마크다운), 고용주의 이윤 π는 자본소득으로
  자본 소유자에게 돌아가며 τᵏ로 과세됩니다. 최저임금(항목 D5)이 고용주의 임금과 경쟁 임금 사이이면 저소득
  가계의 노동시간이 늘고, 경쟁 임금보다 높으면 일자리가 무작위로 배분되어 일자리를 얻지 못한 가계는
  현금이전으로 생활합니다. 이때 S1은 후생 뒤에 네 행을 추가합니다. 자세한 내용은 부록 A.11에 있습니다.
- **고소득 가계의 소비 습관(항목 D7)**: 기본값은 η = 0(습관 없음)입니다. η > 0이면 고소득 가계는 실효 소비
  X = Cᴴ + φ·Gᶜ 중 작년 X의 η배를 넘는 부분만 가치 있게 여기며, 한계효용은 (1−η)/(Xₜ − η·Xₜ₋₁)입니다.
  정상상태에서는 1/X와 같으므로 장기 결과는 바뀌지 않고, 이행경로, 0년 차 승수, 누적 후생만 바뀝니다. 0년 차에
  소비는 덜 뛰고 투자는 더 뜁니다. 경제적 의미는 부록 A.12에 있습니다.
- **단위**: 수준은 조 원, 1인당 금액과 임금은 인구 5,170만 명 기준 1인당 백만 원입니다.
- **S1(기존 균형과 새 균형의 비교)**은 기준 시나리오(기본값은 앱의 기준 경제이며 "⚙ 기준 경제"로
  바꿀 수 있음)와 제어판의 *현재* 설정(G/Y = A1 + C1, 항목 C2가 변화를 일시적으로 만들면 장기에는
  A1로 복귀)을 비교합니다. 따라서 모든 설정(세수 구성, 지출 구성, φ, θ_G, G/Y, 가계 비중)이 차이로
  나타납니다.
- **S2(기존 균형에서 새 균형으로의 이행)**는 경제가 기준 경제의 자본스톡에서 출발하고 현재의
  체제가 영구적으로 도입된다고 가정합니다.
- **소득, 불평등, 후생**은 S1에서 두 정상상태에 대해, S2의 가계소득, 불평등, 후생 탭에서 해마다
  나타납니다. 가계 유형별 노동소득, 자본소득, 시장소득, 가처분소득; 소득 비율, 소비 비율, 임금 비율과
  시장소득과 가처분소득의 세 집단 지니계수(최저임금으로 실업이 생기면 실업자를 별도의 집단으로 둔 네 집단); 그리고 새 균형과 기존 균형에서 새 균형으로의 이동에 걸쳐
  누적된 값으로 나눈 후생지수(기준 경제 = 100, S2에서는 매년 값과 연도별 누적 값)입니다. 경로를 따라
  이 값들은 경로의 자본과 고소득 가계의 소비에서 각 연도의 정태 방정식을 정확히 풀어 구합니다. 후생은
  두 시나리오 모두 현재의 φ를 사용하고 β = 1/(1+r)로 할인합니다. 누적 값은 0년 차부터 100년 차까지를
  합산하고, 그 뒤의 모든 해는 마지막 해의 값으로 셉니다.
- **S3(정부지출의 승수효과)**은 (A) 기준 경제와 (B) G/Y = A1인 현재 설정에서 다른 설정은 그대로 둔
  채 G/Y를 항목 C1만큼 바꿉니다(증가 또는 삭감, 항목 C2에 따라 영구 또는 일시). 불평등과 후생을 뺀
  S1의 각 변수 X에 대해 승수 ΔX/ΔG, 즉 정부지출 변화 1원당 X의 변화를 장기(두 정상상태 비교)와
  충격(정태 방정식을 정확히 푼 이행경로의 0년 차)으로 보고합니다: (A) 장기와 0년 차, (B) 장기와
  0년 차, 그리고 장기 승수 차이 (B)-(A)와 0년 차 승수 차이 (B)-(A).
"""

with st.expander(L("ℹ️ Methodology notes", "ℹ️ 방법론 노트")):
    st.markdown(METHOD_KO if KO else
        """
- **Steady state / equilibrium** is solved exactly: capital/output, public
  capital/output, the consumption share and most tax rates in closed form, and the three
  types' hours and the labor-tax rate by a small Newton iteration.
- **Transition dynamics** are the standard log-linearization around a steady state,
  solved via eigen-decomposition of the reduced-form transition matrix
  (King-Plosser-Rebelo / Blanchard-Kahn method); public capital's own law of motion
  decouples from the private-capital/consumption saddle path and follows the exogenous
  spending path directly. With consumption habit (item D7), high-income households'
  consumption of last year is one more state variable.
- **Technology**: Y = Ā·K^θK·(Kᴳ/K̄ᴳ)^θG·N₁^θ₁·N₂^θ₂ (θK + θ₁ + θ₂ = 1, labor share
  θ₁ + θ₂ = 0.58). The primary labor market N₁ combines high- and middle-income labor
  with a CES aggregator, elasticity of substitution σ = 1.4
  (N₁ = [α(λᴴNᴴ)^ρ + (1−α)(λᴹNᴹ)^ρ]^(1/ρ), ρ = (σ−1)/σ); the secondary market N₂ = λᴸNᴸ
  is low-income labor. Each type's wage wᴴ, wᴹ, wᴸ is its own marginal product.
- **Calibration**: in the default benchmark the weight on leisure θ_L, the secondary
  market's share θ₂ and the skill weight α give hours of one third of time, wᴹ = ½·wᴴ
  and wᴸ = ½·wᴹ; the real interest rate r gives C/Y = 50%; and TFP Ā gives GDP of
  ₩3,000 trillion (Ā sets the units only and changes no ratio). They stay fixed for
  every other setting.
- **Tax mix (item B)**: four taxes together raise revenue equal to total government
  spending G every year, each a fixed share of it (the default benchmark: 50% labor
  tax, 30% capital tax, 20% consumption tax, 0% lump-sum tax); their rates adjust year
  by year so that they do. The capital tax τᵏ on rental income R·K puts a (1-τᵏ) wedge on
  the saving (Euler) margin. The labor tax puts a (1-τⁿ) wedge on high-income
  households' labor-leisure margin and a (1-h·τⁿ) wedge on middle-income households'
  and a (1-hᴸ·τⁿ) wedge on low-income households' (items B2, B3; h = 50% and hᴸ = 20%
  by default). The consumption
  tax puts a 1/(1+τᶜ) wedge on the labor-leisure margin only. The lump-sum tax T is the
  same amount per person for every household, so it puts a wedge on no margin and only
  lowers non-wage income. Because the wedges sit on the *margin*, not on net revenue,
  changing the tax mix alone reshapes the whole steady state.
- **Composition (item A2)**: total government spending G/Y is split into public
  investment Iᴳ (accumulates into Kᴳ, productivity-enhancing if θ_G>0; Kᴳ enters
  production as (Kᴳ/K̄ᴳ)^θG relative to a fixed reference K̄ᴳ of about half the
  benchmark's public capital, so a higher θ_G raises output, and θ_G>0 needs a
  positive Iᴳ share), in-kind transfer Gᶜ (government consumption, valued by households
  through C+φ·Gᶜ), and cash transfer Gᵀ (paid to low-income households and, by the share
  in item A3, 20% by default, to middle-income households). The three
  shares are typed in as percentages; if they don't add up to 100% they are rescaled
  proportionally. Iᴳ and Gᶜ use up output (Y=C+I+Iᴳ+Gᶜ); Gᵀ only moves income.
- **Household types (items D2a and D2b)**: high income (share λᴴ = 1 − λᴹ − λᴸ; own the rest of the
  capital, decide all saving, pay the capital tax and the labor tax at τⁿ, no cash
  transfer), middle income (λᴹ; hold a fixed share of the capital passively, item D3,
  30% by default, and receive its net payout; do not save on their own; pay the capital
  tax and the labor tax at h·τⁿ; the item-A3 share of the cash transfer) and low
  income (λᴸ; no capital, no saving, labor tax at hᴸ·τⁿ, the rest of the cash transfer Gᵀ). Everyone pays the
  consumption tax and the lump-sum tax and benefits from Gᶜ. Transition paths are
  linearized *numerically* around the steady state.
- **Low-income labor market (items D5 and D6)**: competitive by default (wᴸ = labor's
  marginal product). With n < ∞ employers (item D6, set in ⚙ Benchmark) the wage is set
  below the marginal product (a markdown), and the employers' profit π goes to the owners
  of capital as capital income, taxed at τᵏ. A minimum wage (item D5) between the
  employers' wage and the competitive wage raises low-income hours; above the competitive
  wage, jobs go at random to those who want them, and households without one live on the
  cash transfer. S1 then adds four rows after Welfare. Appendix A.11 has the details.
- **Consumption habit of high-income households (item D7)**: off by default (η = 0). With
  η > 0 they value only the part of effective consumption X = Cᴴ + φ·Gᶜ above η times last
  year's X, with marginal utility (1−η)/(Xₜ − η·Xₜ₋₁). In a steady state this equals 1/X,
  so long-run results do not change; only the transition path, the year-0 multipliers and
  accumulated welfare do. At year 0 consumption jumps less and investment more. Appendix
  A.12 explains the economics.
- **Units**: levels in ₩ trillion; per-person amounts and wages in ₩ million per
  person, for a population of 51.7 million.
- **S1 (Comparison between Old and New Equilibrium)** compares a benchmark scenario (by
  default the app's, which "⚙ Benchmark" can replace) against whatever the Control Panel
  is *currently* set to, with G/Y = A1 + C1 (back at A1 in the long run if item C2 makes
  the change temporary), so every control (tax mix, composition, φ, θ_G, G/Y, household
  shares) shows up as a difference there.
- **S2 (Transition from Old to New Equilibrium)** imagines the economy starting at the
  benchmark's capital stocks with the current regime put permanently in place.
- **Incomes, inequality and welfare** appear in S1 for the two steady states and in
  S2's Household's Income, Inequality and Welfare tabs year by year: labor, capital,
  market and disposable income by household type; income, consumption and wage ratios
  and three-group Ginis of market and disposable income (four groups, the unemployed
  being their own, when a minimum wage causes unemployment); and welfare indexes
  (benchmark = 100) split into the new equilibrium and the value accumulated over the
  move from the old to the new equilibrium (in S2, each year and accumulated year by
  year). Along the path these come from solving each year's static equations exactly
  at the path's capital and high-income households' consumption. Welfare uses the
  current φ for both scenarios and discounts with β = 1/(1+r); the accumulated value
  adds up years 0 to 100 and counts the last one for every year after that.
- **S3 (Multiplier Effect of Government Spending)** changes G/Y by the amount in
  item C1 (a rise or a cut, permanent or temporary per item C2) in (A) the benchmark
  and in (B) the current settings at G/Y = A1,
  while every other setting stays as it is. For each of S1's variables X except
  inequality and welfare, it reports the multiplier ΔX/ΔG -- the change in X per dollar
  of the change in government spending -- long-run (from the two steady states) and on
  impact (year 0 of the transition path, whose static equations are solved exactly):
  (A)'s LR and Year0, (B)'s LR and Year0, and the differences (B)-(A) in LR ME and
  (B)-(A) in Year0 ME.
        """
    )

# --------------------------------------------------------------------------
# Appendix: opens in its own browser window (?view=appendix, see appendix.py),
# so students can keep it beside the main page
# --------------------------------------------------------------------------

st.divider()
APPENDIX_QUERY = "?view=appendix" + ("&lang=ko" if KO else "")  # the Appendix in the same language
components.html(
    """
<button id="open" style="width:100%; padding:14px; font-size:22px; font-weight:600;
  font-family:'Source Sans Pro',sans-serif; color:#fff; background:#1f6feb;
  border:none; border-radius:8px; cursor:pointer;">
  📖 """ + L("Appendix: The model, agent by agent", "부록: 경제주체별로 본 모형") + """ &nbsp;↗
</button>
<script>
document.getElementById("open").onclick = () => {
  let url = \"""" + APPENDIX_QUERY + """\";
  try {
    const u = new URL(window.parent.location.href);
    u.search = \"""" + APPENDIX_QUERY + """\"; u.hash = "";
    url = u.href;
  } catch (e) {}
  window.open(url, "bk_appendix", "popup,width=900,height=1000");
};
</script>
""",
    height=72,
)
st.caption(L("Opens in a separate window you can place beside this page. If nothing opens, "
             f"allow pop-ups for this site, or use [this link]({APPENDIX_QUERY}).",
             "이 페이지 옆에 둘 수 있는 별도의 창으로 열립니다. 아무것도 열리지 않으면 이 사이트의 "
             f"팝업을 허용하거나 [이 링크]({APPENDIX_QUERY})를 사용하세요."))

st.divider()
_emblem_path = Path(__file__).parent / "kgu_emblem.png"
if _emblem_path.exists():
    _, _emblem_col, _ = st.columns([1, 1, 1])
    with _emblem_col:
        st.image(str(_emblem_path), use_container_width=True)
