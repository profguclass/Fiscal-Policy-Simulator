"""
Core economics of a neoclassical growth model with government spending, productive
public capital, three household types and two labor markets.

The model:

  Households:        three types, population shares lam_H + lam_M + lam_L = 1:
                       * H, high income:   optimizers; own the share 1-k_M of the
                                           capital and decide all investment.
                       * M, middle income: hand-to-mouth; own the fixed share k_M of
                                           the capital and receive its net payout
                                           k_M*[(1-tau_k)*R*K - I] (= k_M*r*K in steady
                                           state); the share g_M of the cash transfer.
                       * L, low income:    hand-to-mouth; receive the share 1-g_M of
                                           the cash transfer, (1-g_M)*G_T/lam_L each
                                           (middle income: g_M*G_T/lam_M each).
                     Every type has the same preferences:
                       u_t = log(C_t + phi*GC_t) + theta_L * log(1 - N_t)
                     (GC = government consumption; phi in [0,1] is how well it substitutes
                      for private consumption: phi=0 is a pure drain; phi=1 is a perfect
                      substitute)
                     Optional consumption habit of type H (habit = eta, 0 by default): last
                     year's effective consumption X = C + phi*GC of the type is a habit
                     level (external: no household thinks it can change it), so
                       u_t = (1-eta)*log[(X_t - eta*X_{t-1})/(1-eta)] + eta*log X_{t-1}
                             + theta_L*log(1 - N_t),
                     with marginal utility (1-eta)/(X_t - eta*X_{t-1}). In a steady state
                     both equal the values without habit, so only paths change.
  Labor markets:     H and M work in the primary market as two skill types, combined by a
                     CES aggregator with elasticity of substitution sigma:
                       N1 = [a*E_H^rho + (1-a)*E_M^rho]^(1/rho),  rho = (sigma-1)/sigma,
                       E_H = lam_H*N^H,  E_M = lam_M*N^M   (a = alpha_H, the skill weight);
                     L works in the separate secondary market: N2 = lam_L*N^L.
  Technology:        Y_t = A * K_t^theta_K * KG_t^theta_G * N1_t^theta_1 * N2_t^theta_2
                     (theta_K + theta_1 + theta_2 = 1; theta_N = theta_1 + theta_2 is the
                      labor share; KG = public capital stock), so the three wages are
                       w_H = theta_1*Y/N1 * a*(N1/E_H)^(1/sigma),
                       w_M = theta_1*Y/N1 * (1-a)*(N1/E_M)^(1/sigma),
                       w_L = theta_2*Y/N2,
                     and the skill premium is w_H/w_M = a/(1-a) * (E_M/E_H)^(1/sigma).
  Capital accum.:    K_{t+1}  = (1-delta) K_t  + I_t
                     KG_{t+1} = (1-delta) KG_t + IG_t
  Resource constr.:  Y_t = C_t + I_t + IG_t + GC_t         (transfers G_T are not resource-using)
  Government budget: tau_k,t*R_t*K_t + (labor-tax revenue) + tau_c,t*C_t + T_t
                     = IG_t + GC_t + G_T,t

Four taxes, combined in a "tax mix": each raises a fixed share (f_K, f_N, f_C, f_L,
summing to 1) of total government spending G_t every period:

  * capital tax     -- a rate tau_k,t on (gross) rental income from capital R_t*K_t,
                        paid by its owners, high- and middle-income households: a (1-tau_k)
                        wedge on the saving margin only. Revenue tau_k*theta_K*Y.
  * labor tax       -- a rate tau_n,t on high-income households' wages and h*tau_n,t on
                        middle-income households' (h = htm_share, 0.5 by default) and
                        h_L*tau_n,t on low-income households' (h_L = htm_share_L, 0.20
                        by default): a simple progressive scheme.
  * consumption tax -- a rate tau_c,t on private consumption: consumers pay
                        p_t = 1+tau_c,t per unit, a wedge on the labor-leisure margin.
  * lump-sum tax    -- the same amount T_t = f_L*G_t per person, paid by every household
                        (the population is 1).

Total government spending G_t is split into three shares of output that sum to the
total government-spending ratio s_G = IG/Y + GC/Y + G_T/Y:
  * IG   -- public investment, accumulates into a public-capital stock KG that
            raises the productivity of private capital and labor (theta_G).
  * GC   -- government consumption, resource-using and valued by every household
            through the effective consumption X_t = C_t + phi*GC_t.
  * G_T  -- cash transfers to low- and middle-income households; resource-neutral.

Capital (K and KG) accumulates according to the laws of motion above; the
equilibrium has predetermined capital and a forward-looking jump variable
(high-income households' consumption), solved exactly via eigen-decomposition of the
reduced-form transition matrix (King-Plosser-Rebelo / Blanchard-Kahn method).
"""

from __future__ import annotations

from dataclasses import dataclass, replace
from typing import Literal, Optional, Union

import numpy as np

Financing = Union[Literal["capital_tax", "labor_tax", "consumption_tax", "lump_sum_tax"], tuple]

HTM_LABOR_TAX_SHARE = 0.5  # default h: middle-income labor-tax rate, as a share of high-income's
TYPES = ("H", "M", "L")    # high-, middle- and low-income households
LAM_M, LAM_L = 0.5, 0.3    # default population shares of middle- and low-income households
KSHARE_M = 0.30            # default share of private capital owned by middle-income households
HTM_L_TAX_SHARE = 0.20     # default h_L: low-income labor-tax rate, as a share of high-income's
GT_SHARE_M = 0.20          # default share of the cash transfer paid to middle-income households
SIGMA = 1.4                # default elasticity of substitution between H and M labor (Katz-Murphy)


def _tax_mix(financing) -> tuple:
    """Shares (capital tax, labor tax, consumption tax, lump-sum tax) of revenue raised
    by each tax, normalized to sum to 1. Three shares mean no lump-sum tax. Also
    accepts a name ("capital_tax", "labor_tax", "consumption_tax", "lump_sum_tax")."""
    if isinstance(financing, str):
        return {"capital_tax": (1.0, 0.0, 0.0, 0.0), "labor_tax": (0.0, 1.0, 0.0, 0.0),
                "consumption_tax": (0.0, 0.0, 1.0, 0.0),
                "lump_sum_tax": (0.0, 0.0, 0.0, 1.0)}[financing]
    mix = tuple(float(v) for v in financing)
    if len(mix) == 3:
        mix += (0.0,)
    if len(mix) != 4 or min(mix) < 0 or sum(mix) <= 0:
        raise ValueError("The tax mix needs four non-negative shares with a positive sum.")
    return tuple(v / sum(mix) for v in mix)


def _shares(lam_M: float, lam_L: float) -> tuple:
    """Population shares (lam_H, lam_M, lam_L) of the three household types."""
    lam_H = 1.0 - lam_M - lam_L
    if min(lam_H, lam_M, lam_L) <= 0:
        raise ValueError("Household shares: each of the three shares must be above 0, "
                         "and they must sum to 1.")
    return lam_H, lam_M, lam_L


def _primary(E_H, E_M, sigma: float, alpha_H: float) -> tuple:
    """CES primary-market labor N1 of high- and middle-income hours E_H, E_M, and its
    marginal products dN1/dE_H, dN1/dE_M."""
    rho = (sigma - 1.0) / sigma
    N1 = (alpha_H * E_H ** rho + (1.0 - alpha_H) * E_M ** rho) ** (1.0 / rho)
    return (N1, alpha_H * (N1 / E_H) ** (1.0 / sigma),
            (1.0 - alpha_H) * (N1 / E_M) ** (1.0 / sigma))


def _htm_choice(w: float, m: float, GC: float, theta_L: float, phi: float,
                p: float) -> tuple[float, float]:
    """Hand-to-mouth household's static choice: maximize ln(C+phi*GC) + theta_L*ln(1-N)
    subject to p*C = w*N + m, with w its after-labor-tax wage, m its non-wage income
    (cash transfer less the lump-sum tax) and p = 1 + consumption-tax rate. Returns
    (N, C); N is 0 (corner) if non-wage income is so large the household would rather
    not work."""
    N = max(0.0, (w - theta_L * (m + p * phi * GC)) / (w * (1.0 + theta_L)))
    return N, (w * N + m) / p


def _newton(f, x0, tol: float = 1e-13, maxit: int = 100) -> np.ndarray:
    """Damped Newton's method with a numerical Jacobian for a square system f(x) = 0."""
    x = np.array(x0, dtype=float)
    r = np.asarray(f(x), dtype=float)
    for _ in range(maxit):
        if np.max(np.abs(r)) < tol:
            return x
        J = np.empty((len(x), len(x)))
        for j in range(len(x)):
            xh = x.copy()
            step = 1e-7 * max(1.0, abs(x[j]))
            xh[j] += step
            J[:, j] = (np.asarray(f(xh)) - r) / step
        dx = np.linalg.solve(J, -r)
        t = 1.0
        while t > 1e-6:
            r_new = np.asarray(f(x + t * dx), dtype=float)
            if np.all(np.isfinite(r_new)) and np.max(np.abs(r_new)) < np.max(np.abs(r)):
                break
            t *= 0.5
        x, r = x + t * dx, r_new
    if np.max(np.abs(r)) < 1e-9:
        return x
    raise ValueError("The model has no equilibrium for these settings; try less extreme "
                     "values.")


# --------------------------------------------------------------------------
# 1. Steady state
# --------------------------------------------------------------------------

@dataclass
class SteadyState:
    theta_N: float   # labor share theta_1 + theta_2
    theta_N2: float  # secondary labor market's share theta_2
    theta_K: float
    theta_G: float
    delta: float
    r: float
    A: float
    tau_k: float     # capital-tax rate on rental income R*K (owned by high- and middle-income households)
    tau_n: float     # labor-tax rate on high-income wages (middle: htm_share*tau_n; low: htm_share_L*tau_n)
    tau_c: float     # consumption-tax rate on private consumption (every household)
    theta_L: float
    s_G: float       # total government spending share (IG+GC+G_T)/Y
    s_IG: float
    s_GC: float
    s_GT: float
    phi: float       # utility weight of GC in effective consumption C + phi*GC
    tax_mix: tuple   # shares of revenue from (capital, labor, consumption, lump-sum tax)
    lam_M: float     # population share of middle-income households
    lam_L: float     # population share of low-income households
    htm_share: float  # h: middle-income labor-tax rate / high-income's
    sigma: float     # elasticity of substitution between high- and middle-income labor
    alpha_H: float   # CES weight of high-income labor in the primary market
    kshare_M: float  # share of private capital owned by middle-income households
    htm_share_L: float  # h_L: low-income labor-tax rate / high-income's
    gt_share_M: float   # share of the cash transfer paid to middle-income households
    s_I: float
    s_C: float
    Y: float
    K: float
    KG: float
    C: float
    I: float
    G: float          # total government spending IG+GC+G_T
    IG: float
    GC: float
    GT: float
    wH: float         # wage of each type: high and middle income in the primary market,
    wM: float         # low income in the secondary market
    wL: float
    CH: float         # per-capita consumption and hours of each type
    CM: float
    CL: float
    NH: float
    NM: float
    NL: float
    # Shares (capital, labor, consumption, lump-sum) that finance spending above this
    # steady state's G along a path (item C4); None means the same as tax_mix.
    tax_mix_d: Optional[tuple] = None
    # Low-income labor market (defaults = competitive, no minimum wage).
    n_emp: float = np.inf   # number of employers setting the low-income wage
    wbar: float = 0.0       # minimum wage (a level; 0 = none)
    regime: str = "employers"  # 'employers', 'supply' or 'demand' (see _ss_solve_wage_setting)
    pi: float = 0.0         # employers' profit theta_2*Y - wL*lam_L*NL, owned with capital
    e_L: float = 1.0        # low-income employment rate (< 1 only in the 'demand' regime)
    NL_emp: float = 0.0     # hours of an employed low-income household (NL = e_L*NL_emp)
    # eta: consumption habit of high-income households (0 = none). It changes paths only.
    habit: float = 0.0

    @property
    def mix_d(self) -> tuple:
        return self.tax_mix if self.tax_mix_d is None else self.tax_mix_d

    @property
    def theta_1(self) -> float:
        return self.theta_N - self.theta_N2

    @property
    def lam_H(self) -> float:
        return 1.0 - self.lam_M - self.lam_L

    @property
    def shares(self) -> tuple:
        return (self.lam_H, self.lam_M, self.lam_L)

    @property
    def N(self) -> float:
        """Total hours of all households."""
        return self.lam_H * self.NH + self.lam_M * self.NM + self.lam_L * self.NL

    @property
    def L(self) -> float:
        return 1.0 - self.N

    @property
    def w(self) -> float:
        """Average wage: total wage bill / total hours."""
        return self.theta_N * self.Y / self.N

    @property
    def alpha(self) -> float:
        """Labor productivity Y/N."""
        return self.Y / self.N

    @property
    def kappa(self) -> float:
        """Capital per hour K/N."""
        return self.K / self.N

    @property
    def q(self) -> float:
        """After-tax rental rate of capital (1-tau_k)*R, = r + delta in a steady state."""
        return (1.0 - self.tau_k) * self.theta_K * self.Y / self.K

    @property
    def T(self) -> float:
        """Lump-sum tax per person, paid by every household: f_L*G."""
        return self.tax_mix[3] * self.G

    def as_dict(self) -> dict:
        return self.__dict__.copy()


def _ss_solve(theta_N, theta_N2, delta, r, A, theta_G, s_IG, s_GC, s_GT, tax_mix,
              theta_L, phi, lam_M, lam_L, htm_share, sigma, alpha_H, kshare_M=KSHARE_M,
              htm_share_L=HTM_L_TAX_SHARE, gt_share_M=GT_SHARE_M, x0=None, *,
              n_emp=np.inf, wbar=0.0) -> dict:
    """Unvalidated steady state. The capital-tax rate, K/Y, KG/Y, the consumption share
    and the consumer price are known in closed form; Newton's method then solves
    (log E_H, log E_M, log N2, tau_n) from each type's hours adding up and the labor tax
    raising f_N*G. With n_emp employers in the low-income market (np.inf = competitive)
    or a minimum wage wbar > 0, see _ss_solve_wage_setting."""
    if np.isfinite(n_emp) or wbar > 0:
        return _ss_solve_wage_setting(
            theta_N, theta_N2, delta, r, A, theta_G, s_IG, s_GC, s_GT, tax_mix, theta_L,
            phi, lam_M, lam_L, htm_share, sigma, alpha_H, kshare_M, htm_share_L,
            gt_share_M, n_emp, wbar)
    lam_H, _, _ = _shares(lam_M, lam_L)
    theta_K, theta_1, theta_2 = 1.0 - theta_N, theta_N - theta_N2, theta_N2
    if not (0 < theta_2 < theta_N):
        raise ValueError("Each labor market's share of income must be above 0.")
    if not (0 < alpha_H < 1) or sigma <= 0 or sigma == 1:
        raise ValueError("The skill weight must be in (0,1) and σ positive and not 1.")
    if not (0 <= kshare_M < 1):
        raise ValueError("Middle-income capital share: it must be at least 0% and below 100%.")
    if not (0 <= htm_share_L <= 1) or not (0 <= gt_share_M <= 1):
        raise ValueError("The low-income labor-tax rate hᴸ and the middle-income share of the "
                         "cash transfer must each be between 0% and 100%.")
    if theta_G > 0 and s_IG <= 0:
        raise ValueError("With productive public capital (θ_G > 0), firms need public capital "
                         "to produce: set public investment above 0% (item A2), or set θ_G = 0 (item D4).")
    f_K, f_N, f_C, f_L = tax_mix
    s_G = s_IG + s_GC + s_GT
    tau_k = f_K * s_G / theta_K  # capital tax raises f_K*G from theta_K*Y
    if tau_k >= 1:
        raise ValueError("Invalid parameters: the capital-tax rate must be below 100%; "
                         "lower the capital tax's share (item B) or G/Y (item A1).")
    ky = (1.0 - tau_k) * theta_K / (r + delta)  # K/Y from (1-tau_k)*MPK = r + delta
    kgy = s_IG / delta                           # KG/Y
    s_I = delta * ky
    s_C = 1.0 - s_I - s_IG - s_GC
    if s_C <= 0:
        raise ValueError("Government share too large: steady-state consumption share <= 0.")
    p = 1.0 + f_C * s_G / s_C
    scale = A * ky ** theta_K * (kgy ** theta_G if theta_G > 0 else 1.0)

    def solve(x):
        E_H, E_M, N2, tau_n = np.exp(x[0]), np.exp(x[1]), np.exp(x[2]), x[3]
        N1, mH, mM = _primary(E_H, E_M, sigma, alpha_H)
        Y = (scale * N1 ** theta_1 * N2 ** theta_2) ** (1.0 / (1.0 - theta_K - theta_G))
        wH, wM, wL = theta_1 * Y / N1 * mH, theta_1 * Y / N1 * mM, theta_2 * Y / N2
        GC, T = s_GC * Y, f_L * s_G * Y
        # Middle-income households' share of the capital fund's net payout,
        # (1-tau_k)*R*K - delta*K = r*K in steady state.
        div_M = kshare_M * r * ky * Y / lam_M
        NM, CM = _htm_choice((1.0 - htm_share * tau_n) * wM,
                             div_M + gt_share_M * s_GT * Y / lam_M - T, GC, theta_L, phi, p)
        NL, CL = _htm_choice((1.0 - htm_share_L * tau_n) * wL,
                             (1.0 - gt_share_M) * s_GT * Y / lam_L - T, GC,
                             theta_L, phi, p)
        CH = (s_C * Y - lam_M * CM - lam_L * CL) / lam_H
        NH = 1.0 - theta_L * p * (CH + phi * GC) / ((1.0 - tau_n) * wH)
        base = (lam_H * wH * NH + htm_share * lam_M * wM * NM
                + htm_share_L * lam_L * wL * NL)
        resid = [lam_H * NH / E_H - 1.0, lam_M * NM / E_M - 1.0, lam_L * NL / N2 - 1.0,
                 (tau_n * base - f_N * s_G * Y) / Y]
        return dict(Y=Y, wH=wH, wM=wM, wL=wL, tau_n=tau_n, NH=NH, NM=NM, NL=NL,
                    CH=CH, CM=CM, CL=CL, resid=resid)

    if x0 is None:
        x0 = (np.log(0.2 * lam_H), np.log(0.2 * lam_M), np.log(0.2 * lam_L),
              f_N * s_G / theta_N)
    x = _newton(lambda x: solve(x)["resid"], x0)
    sol = solve(x)
    sol.update(x=x, tau_k=tau_k, p=p, s_I=s_I, s_C=s_C, ky=ky, kgy=kgy, s_G=s_G,
               N=lam_H * sol["NH"] + lam_M * sol["NM"] + lam_L * sol["NL"])
    return sol


def _low_income_wage(MPL, Abar, net_factor, n_emp):
    """Wage set by n_emp Cournot employers in the low-income market: the positive root of
    w*(1 + 1/(n*eps)) = MPL, where eps = Abar/(w' - Abar) is the elasticity of low-income
    hours, w' = net_factor*w the after-tax wage and Abar = theta_L*(m + p*phi*GC)."""
    if np.isinf(n_emp):
        return MPL
    a, b = net_factor / (n_emp * Abar), 1.0 - 1.0 / n_emp
    return (-b + np.sqrt(b * b + 4.0 * a * MPL)) / (2.0 * a)


def _ss_solve_wage_setting(theta_N, theta_N2, delta, r, A, theta_G, s_IG, s_GC, s_GT,
                           tax_mix, theta_L, phi, lam_M, lam_L, htm_share, sigma, alpha_H,
                           kshare_M, htm_share_L, gt_share_M, n_emp, wbar) -> dict:
    """Steady state when n_emp employers set the low-income wage (np.inf = competitive)
    and/or a minimum wage wbar (a level; 0 = none) applies. Profits
    pi = theta_2*Y - w_L*N2 go to capital owners in their capital shares and are taxed at
    tau_k, so tau_k becomes a fifth unknown. Regimes, tried in order:
      'employers': the employers' wage w_m is at least wbar;
      'supply':    wbar binds and employers hire every hour offered (MPL >= wbar);
      'demand':    wbar is above the competitive wage; employers hire theta_2*Y/wbar
                   and jobs are rationed at random (employment rate e < 1)."""
    if not (n_emp >= 1):
        raise ValueError("The number of employers in the low-income market must be at least 1.")
    base = _ss_solve(theta_N, theta_N2, delta, r, A, theta_G, s_IG, s_GC, s_GT, tax_mix,
                     theta_L, phi, lam_M, lam_L, htm_share, sigma, alpha_H, kshare_M,
                     htm_share_L, gt_share_M)  # competitive solution: starting point
    lam_H, _, _ = _shares(lam_M, lam_L)
    theta_K, theta_1, theta_2 = 1.0 - theta_N, theta_N - theta_N2, theta_N2
    f_K, f_N, f_C, f_L = tax_mix
    s_G = s_IG + s_GC + s_GT
    kgy = s_IG / delta

    def solve(x, regime):
        E_H, E_M, N2, tau_n, tau_k = np.exp(x[0]), np.exp(x[1]), np.exp(x[2]), x[3], x[4]
        ky = (1.0 - tau_k) * theta_K / (r + delta)
        s_I = delta * ky
        s_C = 1.0 - s_I - s_IG - s_GC
        p = 1.0 + f_C * s_G / s_C
        scale = A * ky ** theta_K * (kgy ** theta_G if theta_G > 0 else 1.0)
        N1, mH, mM = _primary(E_H, E_M, sigma, alpha_H)
        Y = (scale * N1 ** theta_1 * N2 ** theta_2) ** (1.0 / (1.0 - theta_K - theta_G))
        wH, wM, MPL = theta_1 * Y / N1 * mH, theta_1 * Y / N1 * mM, theta_2 * Y / N2
        GC, T = s_GC * Y, f_L * s_G * Y
        mL = (1.0 - gt_share_M) * s_GT * Y / lam_L - T
        net_L = 1.0 - htm_share_L * tau_n
        Abar = theta_L * (mL + p * phi * GC)
        if regime == "employers":
            if np.isfinite(n_emp) and Abar <= 0:
                raise ValueError("With employers setting the low-income wage, low-income "
                                 "households' non-wage income must be positive; lower the "
                                 "lump-sum tax's share (item B).")
            wL = _low_income_wage(MPL, Abar, net_L, n_emp)
        else:
            wL = wbar
        NL_emp, CL_emp = _htm_choice(net_L * wL, mL, GC, theta_L, phi, p)
        if regime == "demand":
            e = N2 / (lam_L * NL_emp)
            CL = e * CL_emp + (1.0 - e) * mL / p
            resid3 = MPL / wbar - 1.0
        else:
            e, CL = 1.0, CL_emp
            resid3 = lam_L * NL_emp / N2 - 1.0
        pi = theta_2 * Y - wL * N2
        div_M = kshare_M * (r * ky * Y + (1.0 - tau_k) * pi) / lam_M
        NM, CM = _htm_choice((1.0 - htm_share * tau_n) * wM,
                             div_M + gt_share_M * s_GT * Y / lam_M - T, GC, theta_L, phi, p)
        CH = (s_C * Y - lam_M * CM - lam_L * CL) / lam_H
        NH = 1.0 - theta_L * p * (CH + phi * GC) / ((1.0 - tau_n) * wH)
        base_tax = lam_H * wH * NH + htm_share * lam_M * wM * NM + htm_share_L * wL * N2
        resid = [lam_H * NH / E_H - 1.0, lam_M * NM / E_M - 1.0, resid3,
                 (tau_n * base_tax - f_N * s_G * Y) / Y,
                 (tau_k * (theta_K * Y + pi) - f_K * s_G * Y) / Y]
        return dict(Y=Y, wH=wH, wM=wM, wL=wL, tau_n=tau_n, tau_k=tau_k, NH=NH, NM=NM,
                    NL=N2 / lam_L, CH=CH, CM=CM, CL=CL, p=p, s_I=s_I, s_C=s_C, ky=ky,
                    kgy=kgy, s_G=s_G, MPL_L=MPL, pi=pi, e_L=e, NL_emp=NL_emp,
                    CL_emp=CL_emp, CL_unemp=mL / p, resid=resid)

    def run(regime, x0):
        x = _newton(lambda x: solve(x, regime)["resid"], x0)
        sol = solve(x, regime)
        sol.update(x=x, regime=regime, n_emp=n_emp, wbar=wbar,
                   N=lam_H * sol["NH"] + lam_M * sol["NM"] + lam_L * sol["NL"])
        return sol

    if np.isinf(n_emp):
        # Competitive: the employers' wage is the market wage base["wL"], and no floor can
        # be supply-constrained, so either the floor does not bind or demand does.
        if wbar <= base["wL"]:
            base.update(regime="employers", n_emp=n_emp, wbar=wbar, pi=0.0, e_L=1.0,
                        NL_emp=base["NL"])
            return base
        sol = run("demand", np.append(base["x"], base["tau_k"]))
    else:
        sol = run("employers", np.append(base["x"], base["tau_k"]))
        if wbar <= sol["wL"]:
            return sol
        sol = run("supply", sol["x"])
        if sol["MPL_L"] >= wbar * (1.0 - 1e-12):
            return sol
        sol = run("demand", sol["x"])
    if not (0.0 < sol["e_L"] <= 1.0 + 1e-12):
        raise ValueError("The minimum wage is so high that no low-income job survives; "
                         "lower the minimum wage (item D5).")
    return sol


def steady_state(theta_N: float, theta_N2: float, delta: float, r: float, A: float,
                 theta_G: float, s_IG: float, s_GT: float, tax_mix, theta_L: float,
                 alpha_H: float, s_GC: float = 0.0, phi: float = 0.0,
                 lam_M: float = LAM_M, lam_L: float = LAM_L,
                 htm_share: float = HTM_LABOR_TAX_SHARE, sigma: float = SIGMA,
                 kshare_M: float = KSHARE_M, htm_share_L: float = HTM_L_TAX_SHARE,
                 gt_share_M: float = GT_SHARE_M, n_emp: float = np.inf,
                 wbar: float = 0.0) -> SteadyState:
    """Exact steady state of the model for given parameters, government-spending
    composition (s_IG, s_GC, s_GT), and tax mix. n_emp employers set the low-income
    wage (np.inf = competitive); wbar is a minimum wage (a level; 0 = none)."""
    mix = _tax_mix(tax_mix)
    sol = _ss_solve(theta_N, theta_N2, delta, r, A, theta_G, s_IG, s_GC, s_GT, mix,
                    theta_L, phi, lam_M, lam_L, htm_share, sigma, alpha_H, kshare_M,
                    htm_share_L, gt_share_M, n_emp=n_emp, wbar=wbar)
    if not (0 < sol["NH"] < 1):
        raise ValueError(f"Implied high-income hours N={sol['NH']:.3f} are outside (0,1).")
    if sol["NM"] >= 1 or sol["NL"] >= 1 or sol.get("NL_emp", 0.0) >= 1:
        raise ValueError("The lump-sum tax exceeds what a middle- or low-income household can "
                         "earn even working all its time; lower the lump-sum tax's share (item B).")
    if min(sol["CH"], sol["CM"], sol["CL"]) <= 0:
        raise ValueError("Implied consumption of one household type is <= 0; "
                         "try different household shares or a different composition.")
    if sol.get("e_L", 1.0) < 1 and sol["CL_unemp"] <= 0:
        raise ValueError("With the minimum wage some low-income households are unemployed, "
                         "and their cash transfer does not cover the lump-sum tax; lower the "
                         "lump-sum tax's share (item B) or the minimum wage (item D5).")
    if not (0 <= sol["tau_n"] < 1):
        raise ValueError("Implied labor-tax rate is outside [0,1); lower the labor tax's "
                         "share (item B) or G/Y (item A1).")
    Y, s_G = sol["Y"], sol["s_G"]
    return SteadyState(
        theta_N=theta_N, theta_N2=theta_N2, theta_K=1.0 - theta_N, theta_G=theta_G,
        delta=delta, r=r, A=A, tau_k=sol["tau_k"], tau_n=sol["tau_n"], tau_c=sol["p"] - 1.0,
        theta_L=theta_L, s_G=s_G, s_IG=s_IG, s_GC=s_GC, s_GT=s_GT, phi=phi, tax_mix=mix,
        lam_M=lam_M, lam_L=lam_L, htm_share=htm_share, sigma=sigma, alpha_H=alpha_H,
        kshare_M=kshare_M, htm_share_L=htm_share_L, gt_share_M=gt_share_M,
        s_I=sol["s_I"], s_C=sol["s_C"],
        Y=Y, K=sol["ky"] * Y, KG=sol["kgy"] * Y, C=sol["s_C"] * Y, I=sol["s_I"] * Y,
        G=s_G * Y, IG=s_IG * Y, GC=s_GC * Y, GT=s_GT * Y,
        wH=sol["wH"], wM=sol["wM"], wL=sol["wL"], CH=sol["CH"], CM=sol["CM"], CL=sol["CL"],
        NH=sol["NH"], NM=sol["NM"], NL=sol["NL"],
        n_emp=n_emp, wbar=wbar, regime=sol.get("regime", "employers"),
        pi=sol.get("pi", 0.0), e_L=sol.get("e_L", 1.0), NL_emp=sol.get("NL_emp", sol["NL"]),
    )


def steady_state_for_policy(theta_N: float, theta_N2: float, delta: float, r: float,
                            A: float, theta_G: float, s_G_total: float, f_IG: float,
                            f_GT: float, theta_L: float, tax_mix, alpha_H: float,
                            f_GC: float = 0.0, phi: float = 0.0, lam_M: float = LAM_M,
                            lam_L: float = LAM_L, htm_share: float = HTM_LABOR_TAX_SHARE,
                            sigma: float = SIGMA, kshare_M: float = KSHARE_M,
                            htm_share_L: float = HTM_L_TAX_SHARE,
                            gt_share_M: float = GT_SHARE_M, n_emp: float = np.inf,
                            wbar: float = 0.0) -> SteadyState:
    """Steady state for a given total government-spending ratio s_G_total, split
    into fixed composition fractions f_IG+f_GC+f_GT=1 of that total."""
    s_IG, s_GC, s_GT = s_G_total * f_IG, s_G_total * f_GC, s_G_total * f_GT
    return steady_state(theta_N, theta_N2, delta, r, A, theta_G, s_IG, s_GT, tax_mix,
                        theta_L, alpha_H, s_GC=s_GC, phi=phi, lam_M=lam_M, lam_L=lam_L,
                        htm_share=htm_share, sigma=sigma, kshare_M=kshare_M,
                        htm_share_L=htm_share_L, gt_share_M=gt_share_M, n_emp=n_emp,
                        wbar=wbar)


def calibrate(theta_N: float, delta: float, r: float, A: float, theta_G: float,
              s_IG: float, s_GT: float, tax_mix, N_target: float, premium_M: float,
              premium_L: float, s_GC: float = 0.0, phi: float = 0.0, lam_M: float = LAM_M,
              lam_L: float = LAM_L, htm_share: float = HTM_LABOR_TAX_SHARE,
              sigma: float = SIGMA, kshare_M: float = KSHARE_M,
              htm_share_L: float = HTM_L_TAX_SHARE, gt_share_M: float = GT_SHARE_M) -> tuple:
    """Choose theta_L (weight on leisure), theta_N2 (the secondary labor market's share
    of income) and alpha_H (the CES weight of high-income labor) so that, in the steady
    state, total hours equal N_target, w_M = premium_M * w_H and w_L = premium_L * w_M.
    Returns (theta_L, theta_N2, alpha_H)."""
    mix = _tax_mix(tax_mix)
    lam_H, _, _ = _shares(lam_M, lam_L)
    guess = {"x": None}

    def resid(z):
        sol = _ss_solve(theta_N, z[1], delta, r, A, theta_G, s_IG, s_GC, s_GT, mix,
                        np.exp(z[0]), phi, lam_M, lam_L, htm_share, sigma, z[2],
                        kshare_M, htm_share_L, gt_share_M, x0=guess["x"])
        guess["x"] = sol["x"]
        return [sol["N"] - N_target, sol["wM"] / sol["wH"] - premium_M,
                sol["wL"] / sol["wM"] - premium_L]

    # Start from equal hours per person: wage bills are then proportional to
    # population share times wage.
    bill_H, bill_M, bill_L = lam_H, lam_M * premium_M, lam_L * premium_M * premium_L
    odds = (lam_H / lam_M) ** (1.0 / sigma) / premium_M  # alpha_H/(1-alpha_H)
    z0 = (np.log(2.0), theta_N * bill_L / (bill_H + bill_M + bill_L), odds / (1.0 + odds))
    z = _newton(resid, z0, tol=1e-12)
    return float(np.exp(z[0])), float(z[1]), float(z[2])


# --------------------------------------------------------------------------
# 2. Log-linear dynamics
# --------------------------------------------------------------------------

def _surplus(ss: SteadyState, X: float, xlag: float) -> float:
    """High-income households' effective consumption X above their habit level, over
    1-eta: (X - eta*X_{t-1})/(1-eta), with xlag the log-deviation of X_{t-1} from `ss`.
    It equals X without habit and in a steady state; nan if X is below the habit level."""
    s = (X - ss.habit * (ss.CH + ss.phi * ss.GC) * np.exp(xlag)) / (1.0 - ss.habit)
    return s if s > 0 else np.nan


def _eval(ss: SteadyState, k: float, c: float, u, kg: float, xlag: float = 0.0) -> dict:
    """Static block plus capital accumulation and the Euler return, at log-deviations
    (k, c=high-income consumption, kg, xlag=last year's high-income effective
    consumption, which matters only with habit) from `ss` and spending deviations u = (u_IG,
    u_GC, u_GT), each a change in that part of G as a fraction of the steady state's G;
    in levels. Newton's method solves (log E_H, log E_M, log N2, tau_n, p, D): each type's
    hours add up, the labor tax raises f_N*G, the consumption tax f_C*G, and D is the
    capital fund's net payout (1-tau_k)*R*K - I, of which middle-income households
    receive the share k_M. The
    capital-tax rate is f_K*G / (theta_K*Y), since rental income is theta_K*Y. The
    lump-sum tax is f_L*G per person. Along a path, spending above ss.G is financed by
    the shares ss.mix_d instead (item C4). With employers setting the low-income wage or
    a minimum wage, see _eval_wage_setting."""
    if _wage_setting(ss):
        return _eval_wage_setting(ss, k, c, u, kg, xlag)
    lam_H, lam_M, lam_L = ss.shares
    theta_L, phi, h = ss.theta_L, ss.phi, ss.htm_share
    K, CH, KG = ss.K * np.exp(k), ss.CH * np.exp(c), ss.KG * np.exp(kg)
    u_IG, u_GC, u_GT = u
    IG, GC, GT = ss.IG + ss.G * u_IG, ss.GC + ss.G * u_GC, ss.GT + ss.G * u_GT
    G = IG + GC + GT
    # Revenue each tax must raise: its share of ss.G, plus its share (mix_d) of the
    # spending above ss.G -- the same as f*G when mix_d is tax_mix.
    R_K, R_N, R_C, T = (f * ss.G + d * (G - ss.G) for f, d in zip(ss.tax_mix, ss.mix_d))
    S_H = _surplus(ss, CH + phi * GC, xlag)
    base_Y = ss.A * K ** ss.theta_K * (KG ** ss.theta_G if (ss.theta_G > 0 and KG > 0) else 1.0)

    def block(x):
        E_H, E_M, N2, tau_n, p = np.exp(x[0]), np.exp(x[1]), np.exp(x[2]), x[3], x[4]
        D = x[5] * ss.Y
        N1, mH, mM = _primary(E_H, E_M, ss.sigma, ss.alpha_H)
        Y = base_Y * N1 ** ss.theta_1 * N2 ** ss.theta_N2
        wH, wM, wL = ss.theta_1 * Y / N1 * mH, ss.theta_1 * Y / N1 * mM, ss.theta_N2 * Y / N2
        NM, CM = _htm_choice((1.0 - h * tau_n) * wM,
                             ss.kshare_M * D / lam_M + ss.gt_share_M * GT / lam_M - T, GC,
                             theta_L, phi, p)
        NL, CL = _htm_choice((1.0 - ss.htm_share_L * tau_n) * wL,
                             (1.0 - ss.gt_share_M) * GT / lam_L - T, GC, theta_L, phi, p)
        NH = 1.0 - theta_L * p * S_H / ((1.0 - tau_n) * wH)
        C = lam_H * CH + lam_M * CM + lam_L * CL
        base = lam_H * wH * NH + h * lam_M * wM * NM + ss.htm_share_L * lam_L * wL * NL
        resid = [lam_H * NH / E_H - 1.0, lam_M * NM / E_M - 1.0, lam_L * NL / N2 - 1.0,
                 (tau_n * base - R_N) / ss.Y, ((p - 1.0) * C - R_C) / ss.Y,
                 # payout = after-tax rental income (1-tau_k)*theta_K*Y - investment
                 (D - (ss.theta_K * Y - R_K - (Y - C - IG - GC))) / ss.Y]
        return dict(Y=Y, wH=wH, wM=wM, wL=wL, tau_n=tau_n, p=p, NH=NH, NM=NM,
                    NL=NL, CH=CH, CM=CM, CL=CL, C=C, D=D, resid=resid)

    x0 = (np.log(lam_H * ss.NH), np.log(lam_M * ss.NM), np.log(lam_L * ss.NL), ss.tau_n,
          1.0 + ss.tau_c, ss.r * ss.K / ss.Y)
    e = block(_newton(lambda x: block(x)["resid"], x0))
    Y = e["Y"]
    e["N"] = lam_H * e["NH"] + lam_M * e["NM"] + lam_L * e["NL"]
    e["tau_k"] = R_K / (ss.theta_K * Y)
    e["I"] = Y - e["C"] - IG - GC
    e["Knext"] = (1.0 - ss.delta) * K + e["I"]
    e["R"] = 1.0 + (1.0 - e["tau_k"]) * ss.theta_K * Y / K - ss.delta
    return e


def _wage_setting(ss: SteadyState) -> bool:
    """True if the low-income labor market departs from the competitive default: fewer
    than infinitely many employers, or a minimum wage. Only then do the steady state and
    the path use the wage-setting blocks; the default model runs unchanged."""
    return bool(np.isfinite(ss.n_emp) or ss.wbar > 0)


def _eval_wage_setting(ss: SteadyState, k: float, c: float, u, kg: float,
                       xlag: float = 0.0, regime: Optional[str] = None) -> dict:
    """_eval for a low-income market with n_emp wage-setting employers and/or a minimum
    wage ss.wbar, in the given regime (default: the steady state's own, ss.regime; see
    _ss_solve_wage_setting). Employers' profit pi = theta_2*Y - wL*N2 is capital income: it
    is taxed at tau_k = R_K/(theta_K*Y + pi) and paid out with the capital fund. Also
    returns 'regime_ok': whether this year's allocation is consistent with the regime."""
    regime = ss.regime if regime is None else regime
    lam_H, lam_M, lam_L = ss.shares
    theta_L, phi, h, hL = ss.theta_L, ss.phi, ss.htm_share, ss.htm_share_L
    K, CH, KG = ss.K * np.exp(k), ss.CH * np.exp(c), ss.KG * np.exp(kg)
    u_IG, u_GC, u_GT = u
    IG, GC, GT = ss.IG + ss.G * u_IG, ss.GC + ss.G * u_GC, ss.GT + ss.G * u_GT
    G = IG + GC + GT
    R_K, R_N, R_C, T = (f * ss.G + d * (G - ss.G) for f, d in zip(ss.tax_mix, ss.mix_d))
    S_H = _surplus(ss, CH + phi * GC, xlag)
    base_Y = ss.A * K ** ss.theta_K * (KG ** ss.theta_G if (ss.theta_G > 0 and KG > 0) else 1.0)
    mL = (1.0 - ss.gt_share_M) * GT / lam_L - T

    def block(x):
        E_H, E_M, N2, tau_n, p = np.exp(x[0]), np.exp(x[1]), np.exp(x[2]), x[3], x[4]
        D = x[5] * ss.Y
        N1, mH, mM = _primary(E_H, E_M, ss.sigma, ss.alpha_H)
        Y = base_Y * N1 ** ss.theta_1 * N2 ** ss.theta_N2
        wH, wM, MPL = ss.theta_1 * Y / N1 * mH, ss.theta_1 * Y / N1 * mM, ss.theta_N2 * Y / N2
        net_L = 1.0 - hL * tau_n
        Abar = theta_L * (mL + p * phi * GC)
        wL = _low_income_wage(MPL, Abar, net_L, ss.n_emp) if regime == "employers" else ss.wbar
        NL_emp, CL_emp = _htm_choice(net_L * wL, mL, GC, theta_L, phi, p)
        if regime == "demand":
            e_L = N2 / (lam_L * NL_emp)
            CL = e_L * CL_emp + (1.0 - e_L) * mL / p
            resid3 = MPL / ss.wbar - 1.0
        else:
            e_L, CL = 1.0, CL_emp
            resid3 = lam_L * NL_emp / N2 - 1.0
        pi = ss.theta_N2 * Y - wL * N2
        NM, CM = _htm_choice((1.0 - h * tau_n) * wM,
                             ss.kshare_M * D / lam_M + ss.gt_share_M * GT / lam_M - T, GC,
                             theta_L, phi, p)
        NH = 1.0 - theta_L * p * S_H / ((1.0 - tau_n) * wH)
        C = lam_H * CH + lam_M * CM + lam_L * CL
        base = lam_H * wH * NH + h * lam_M * wM * NM + hL * wL * N2
        resid = [lam_H * NH / E_H - 1.0, lam_M * NM / E_M - 1.0, resid3,
                 (tau_n * base - R_N) / ss.Y, ((p - 1.0) * C - R_C) / ss.Y,
                 # payout = after-tax capital income incl. profits - investment
                 (D - (ss.theta_K * Y + pi - R_K - (Y - C - IG - GC))) / ss.Y]
        return dict(Y=Y, wH=wH, wM=wM, wL=wL, tau_n=tau_n, p=p, NH=NH, NM=NM,
                    NL=N2 / lam_L, CH=CH, CM=CM, CL=CL, C=C, D=D, MPL_L=MPL, pi=pi,
                    e_L=e_L, NL_emp=NL_emp, CL_emp=CL_emp, CL_unemp=mL / p, Abar=Abar,
                    net_L=net_L, resid=resid)

    x0 = (np.log(lam_H * ss.NH), np.log(lam_M * ss.NM), np.log(lam_L * ss.NL), ss.tau_n,
          1.0 + ss.tau_c, (ss.r * ss.K + (1.0 - ss.tau_k) * ss.pi) / ss.Y)
    e = block(_newton(lambda x: block(x)["resid"], x0))
    Y = e["Y"]
    e["N"] = lam_H * e["NH"] + lam_M * e["NM"] + lam_L * e["NL"]
    e["tau_k"] = R_K / (ss.theta_K * Y + e["pi"])
    e["I"] = Y - e["C"] - IG - GC
    e["Knext"] = (1.0 - ss.delta) * K + e["I"]
    e["R"] = 1.0 + (1.0 - e["tau_k"]) * ss.theta_K * Y / K - ss.delta
    # Is the regime right for this year? (tolerances absorb solver noise)
    tol = 1e-9
    if regime == "employers":
        e["regime_ok"] = e["wL"] >= ss.wbar * (1.0 - tol)
    elif regime == "supply":
        eps = e["Abar"] / (e["net_L"] * ss.wbar - e["Abar"])
        mc = ss.wbar * (1.0 + 1.0 / (ss.n_emp * eps)) if np.isfinite(ss.n_emp) else ss.wbar
        e["regime_ok"] = ss.wbar * (1.0 - tol) <= e["MPL_L"] <= mc * (1.0 + tol)
    else:
        e["regime_ok"] = 0.0 < e["e_L"] <= 1.0 + tol
    return e


# Rows of TransitionPath.state; xlag is last year's high-income effective consumption.
STATE_ROWS = ("k", "c", "u_IG", "u_GC", "u_GT", "kg", "xlag")
_PATH_VARS = ("Y", "N", "C", "I", "Knext", "R", "p", "NH", "NM", "NL", "CM", "CL",
              "wH", "wM", "wL")


def _linearization(ss: SteadyState) -> dict:
    """Numerical first-order coefficients of the model around `ss`, as gradient rows
    w.r.t. the STATE_ROWS (k, c, u_IG, u_GC, u_GT, kg, xlag): `grads` for each reported
    variable's log-deviation, `x` for high-income effective consumption X, and `m` for
    the cost of a unit of spending in marginal utility, m = -log(marginal utility) + pi.

    Euler equation in logs: m_t = m_{t+1} - rho_{t+1}, with
    m_t = (x_t - eta*x_{t-1})/(1-eta) + pi_t, eta the habit (0 = none: m = x + pi), pi the
    consumer price 1+tau_c, rho the gross after-tax return; pi and rho are linear in the
    state through their gradients."""
    h = 1e-6
    n = len(STATE_ROWS)
    grads = {}
    refs = {"Knext": ss.K, "R": 1.0 + ss.r, "p": 1.0 + ss.tau_c}
    for j, name in enumerate(STATE_ROWS):
        up, dn = np.zeros(n), np.zeros(n)
        up[j], dn[j] = h, -h
        e_up = _eval(ss, up[0], up[1], up[2:5], up[5], up[6])
        e_dn = _eval(ss, dn[0], dn[1], dn[2:5], dn[5], dn[6])
        for var in _PATH_VARS:
            ref = refs[var] if var in refs else getattr(ss, var)
            if ref <= 0:
                continue  # hours at the corner 0 stay at 0 for small deviations
            grads.setdefault(var, np.zeros(n))[j] = \
                (np.log(e_up[var] / ref) - np.log(e_dn[var] / ref)) / (2 * h)

    X_H = ss.CH + ss.phi * ss.GC
    x = np.zeros(n)
    x[1], x[3] = ss.CH / X_H, ss.phi * ss.G / X_H  # X moves with consumption and Gᶜ only
    m = x / (1.0 - ss.habit) + grads["p"]
    m[6] -= ss.habit / (1.0 - ss.habit)
    return dict(grads=grads, x=x, m=m)


def _kg_hat_path(ss: SteadyState, u_full: np.ndarray, kg0: float) -> np.ndarray:
    """Public capital's own law of motion decouples from the K/C saddle-path system:
    kg_hat_{t+1} = (1-delta)*kg_hat_t + delta*(IG_t - IG)/IG, given the (exogenous)
    public-investment deviation u_IG = (IG_t - IG)/G. Returns T+1 values (kg_hat_0 ..
    kg_hat_T), the extra period letting Euler-equation forcing terms reference kg_hat_{T}
    = kg_hat one step beyond the spending path. Without public investment in `ss` there
    is no public capital to measure deviations against, so kg_hat stays at kg0."""
    T = len(u_full)
    kg = np.zeros(T + 1)
    kg[0] = kg0
    ig = np.concatenate([u_full[:, 0], [0.0]]) * (ss.G / ss.IG if ss.IG > 0 else 0.0)
    for t in range(T):
        kg[t + 1] = (1.0 - ss.delta) * kg[t] + ss.delta * ig[t]
    return kg


def _solve_saddle_path(coeffs: dict, k0: float, x0: float, u_full: np.ndarray,
                        kg_full: np.ndarray) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """Exact saddle-path solution of the linear perfect-foresight system (hats dropped)

        k_{t+1}    = Phi . s_t
        xlag_{t+1} = x . s_t
        m . s_t    = (m - rho) . s_{t+1}        (Euler equation)

    where s_t = (k, c, u_IG, u_GC, u_GT, kg, xlag)_t (see STATE_ROWS) and Phi, x, m, rho are
    the rows of `_linearization`, solved via eigen-decomposition (King-Plosser-Rebelo /
    Blanchard-Kahn method), for T periods. u_full has shape (T, 3); kg is supplied
    exogenously as a length-(T+1) array (it is solved separately -- see `_kg_hat_path` --
    since its own law of motion does not depend on the other variables; the extra period
    lets the Euler equation reference kg_{t+1} at t=T-1). k and xlag are predetermined and
    c jumps, so the system needs two stable roots and one unstable root. Without habit
    xlag affects nothing: its root is 0 and k and c follow the two-variable system.
    Returns the paths of k, c and xlag.

    A naive forward "shooting" simulation is numerically unstable here because the
    unstable root is iterated hundreds of times, amplifying floating-point noise
    geometrically. Instead we (i) diagonalize the reduced-form transition matrix, (ii)
    pin the forward-looking (unstable) eigen-component at each date to the exact present
    value of *remaining* future forcing terms (so it never explodes), and (iii)
    propagate the predetermined (stable) eigen-components forward from (k0, x0), which is
    numerically safe since |lambda_stable| < 1.
    """
    Phi, x, m = coeffs["grads"]["Knext"], coeffs["x"], coeffs["m"]
    m1 = m - coeffs["grads"]["R"]  # row on s_{t+1} in the Euler equation
    endo, exo = [0, 6, 1], [2, 3, 4, 5]  # (k, xlag, c) and (u_IG, u_GC, u_GT, kg)

    def euler(row_now, k_next, x_next):  # c_{t+1} from the Euler equation
        return (row_now - m1[0] * k_next - m1[6] * x_next) / m1[1]

    M = np.array([Phi[endo], x[endo], euler(m[endo], Phi[endo], x[endo])])
    vals, vecs = np.linalg.eig(M)
    if np.max(np.abs(vals.imag)) > 1e-8:
        raise RuntimeError("Complex eigenvalues encountered; parameters imply oscillatory "
                            "dynamics not supported by this simplified solver.")
    order = np.argsort(np.abs(vals.real))
    vals = vals.real[order]
    V = vecs.real[:, order]
    if not (abs(vals[1]) < 1.0 < abs(vals[2])):
        raise RuntimeError("Model is not saddle-path stable for these parameters "
                            "(need exactly one root outside the unit circle).")

    T = len(u_full)
    f = np.column_stack([np.vstack([u_full, np.zeros((1, 3))]), kg_full])  # (T+1, 4)
    Nk, Nx = f[:T] @ Phi[exo], f[:T] @ x[exo]
    Nc = euler(f[:T] @ m[exo] - f[1:] @ m1[exo], Nk, Nx)
    n = np.stack([Nk, Nx, Nc], axis=1) @ np.linalg.inv(V).T  # forcing in the eigen-basis

    zeta = np.zeros((3, T))
    running = 0.0
    for t in range(T - 1, -1, -1):
        running = (n[t, 2] + running) / vals[2]
        zeta[2, t] = -running

    zeta[:2, 0] = np.linalg.solve(V[:2, :2], np.array([k0, x0]) - V[:2, 2] * zeta[2, 0])
    for t in range(T - 1):
        zeta[:2, t + 1] = vals[:2] * zeta[:2, t] + n[t, :2]

    k, xlag, c = V @ zeta
    return k, c, xlag


@dataclass
class TransitionPath:
    years: np.ndarray
    # % deviations from the steady state being linearized around
    Y: np.ndarray
    C: np.ndarray
    I: np.ndarray
    K: np.ndarray
    KG: np.ndarray
    N: np.ndarray    # total hours
    W: np.ndarray    # average wage
    WH: np.ndarray   # wage of each household type
    WM: np.ndarray
    WL: np.ndarray
    G: np.ndarray
    r_bp: np.ndarray  # real interest rate, deviation in basis points (annualized)
    # Per-capita consumption and hours of each household type.
    CH: np.ndarray
    CM: np.ndarray
    CL: np.ndarray
    NH: np.ndarray
    NM: np.ndarray
    NL: np.ndarray
    # Deviations (k, high-income c, u_IG, u_GC, u_GT, kg, xlag) -- see STATE_ROWS -- from
    # the steady state the path is linearized around, shape (7, T): the input to
    # `household_outcomes`.
    state: Optional[np.ndarray] = None
    # Years whose allocation does not fit the regime the path was solved in (only with
    # wage-setting employers or a minimum wage; see check_regimes). Empty = none.
    regime_breaks: tuple = ()


def habit_start(ss_from: SteadyState, ss_ref: SteadyState) -> float:
    """Year 0's xlag for an economy that was in the steady state ss_from: its high-income
    effective consumption as a log-deviation from ss_ref's (both valued with ss_ref's phi)."""
    return float(np.log((ss_from.CH + ss_ref.phi * ss_from.GC)
                        / (ss_ref.CH + ss_ref.phi * ss_ref.GC)))


def simulate_transition(ss_ref: SteadyState, u_path: np.ndarray,
                         k0: float = 0.0, kg0: float = 0.0, T_sim: int = 300,
                         x0: float = 0.0) -> TransitionPath:
    """Simulate the perfect-foresight transition path in deviations from steady state
    `ss_ref`, given an exogenous path of spending deviations `u_path`, shape (n, 3): the
    changes in (IG, GC, GT), each as a fraction of ss_ref's G, padded with zeros
    afterwards; and initial log-deviations of capital, k0/kg0, and of last year's high-income
    effective consumption, x0 (see habit_start; it matters only with habit)."""
    coeffs = _linearization(ss_ref)

    u_path = np.asarray(u_path, dtype=float).reshape(-1, 3)
    u_full = np.zeros((T_sim, 3))
    n_u = min(len(u_path), T_sim)
    u_full[:n_u] = u_path[:n_u]

    kg_full_ext = _kg_hat_path(ss_ref, u_full, kg0)  # length T_sim+1
    k, c, xlag = _solve_saddle_path(coeffs, k0, x0, u_full, kg_full_ext)
    kg_full = kg_full_ext[:T_sim]
    state = np.vstack([k, c, u_full.T, kg_full, xlag])
    gr = coeffs["grads"]

    def dev(var):  # % log-deviation; hours at the corner 0 stay at 0
        return 100.0 * (gr[var] @ state) if var in gr else np.zeros(T_sim)

    # Marginal utility of a unit of spending, inverted: (C^H + phi*GC)*p without habit.
    x = coeffs["m"] @ state
    r_dev_bp = np.zeros_like(c)
    r_dev_bp[:-1] = 10000.0 * (1.0 + ss_ref.r) * (x[1:] - x[:-1])
    r_dev_bp[-1] = r_dev_bp[-2]

    Y, N = dev("Y"), dev("N")
    breaks = check_regimes(ss_ref, state) if _wage_setting(ss_ref) else ()
    return TransitionPath(
        years=np.arange(T_sim), Y=Y, C=dev("C"), I=dev("I"), K=100.0 * k, KG=100.0 * kg_full,
        N=N, W=Y - N, WH=dev("wH"), WM=dev("wM"), WL=dev("wL"),  # average wage: theta_N*Y/N
        G=100.0 * np.log1p(u_full.sum(axis=1)), r_bp=r_dev_bp,
        CH=100.0 * c, CM=dev("CM"), CL=dev("CL"), NH=dev("NH"), NM=dev("NM"), NL=dev("NL"),
        state=state, regime_breaks=breaks)


def check_regimes(ss: SteadyState, state: np.ndarray, years: int = 100) -> tuple:
    """Years (among the first `years`) in which the low-income market, solved exactly
    at the path's state, would leave the regime of `ss` that the path is linearized in,
    e.g. a minimum wage that stops binding as capital adjusts. The path is then only
    approximate in those years."""
    out = []
    for t in range(min(years, state.shape[1])):
        k, c, u_IG, u_GC, u_GT, kg, xlag = state[:, t]
        if not _eval_wage_setting(ss, k, c, (u_IG, u_GC, u_GT), kg, xlag)["regime_ok"]:
            out.append(t)
    return tuple(out)


# --------------------------------------------------------------------------
# 3. Convenience: a full "policy experiment" bundling steady states + path
# --------------------------------------------------------------------------

@dataclass
class PolicyExperiment:
    ss_old: SteadyState
    ss_new: SteadyState
    path: Optional[TransitionPath]
    multiplier_long_run: float
    multiplier_impact: Optional[float]


def run_experiment(theta_N: float, theta_N2: float, delta: float, r: float, A: float,
                   theta_G: float, s_G_old: float, s_G_new: float, f_IG: float, f_GT: float,
                   theta_L: float, alpha_H: float, financing: Financing, permanent: bool,
                   duration_years: int = 4, T_sim: int = 300, f_GC: float = 0.0,
                   phi: float = 0.0, lam_M: float = LAM_M, lam_L: float = LAM_L,
                   f_new: Optional[tuple] = None, htm_share: float = HTM_LABOR_TAX_SHARE,
                   sigma: float = SIGMA, kshare_M: float = KSHARE_M,
                   htm_share_L: float = HTM_L_TAX_SHARE,
                   gt_share_M: float = GT_SHARE_M,
                   financing_change: Optional[Financing] = None,
                   n_emp: float = np.inf, wbar: float = 0.0,
                   habit: float = 0.0) -> PolicyExperiment:
    """Full comparative-steady-state + transition-path experiment for a change in total
    government spending from s_G_old, with composition fractions (f_IG, f_GC, f_GT), to
    s_G_new, with composition f_new = (f_IG, f_GC, f_GT) of the new total (by default
    the same fractions). A temporary change raises each part of G by its change between
    the two steady states. financing_change (item C4) is the tax mix of the change itself:
    the new steady state raises s_G_old*Y with `financing` and (s_G_new - s_G_old)*Y with
    it, and a temporary change is financed by it while it lasts. Its shares sum to 1 but
    may be negative (a tax cut swapped for another tax), as long as no tax's total revenue
    is. By default the change is financed like the rest. n_emp employers set the
    low-income wage (np.inf = competitive); wbar is a minimum wage (a level; 0 = none),
    in force in both steady states and along the path. habit is high-income households'
    consumption habit eta (0 = none), which changes the path only."""
    mix = _tax_mix(financing)
    mix_new = mix
    if financing_change is not None:
        d = tuple(float(v) for v in financing_change)
        if len(d) == 3:
            d += (0.0,)
        if len(d) != 4 or abs(sum(d)) < 1e-12:
            raise ValueError("The tax mix of the change needs four shares with a non-zero sum.")
        d = tuple(v / sum(d) for v in d)
        mix_new = tuple((s_G_old * f + (s_G_new - s_G_old) * x) / s_G_new for f, x in zip(mix, d))
        if min(mix_new) < -1e-12:
            raise ValueError("The tax mix of the change (item C4) would make a tax's revenue "
                             "negative.")
        mix_new = tuple(max(v, 0.0) for v in mix_new)
    common = dict(phi=phi, lam_M=lam_M, lam_L=lam_L, htm_share=htm_share, sigma=sigma,
                  kshare_M=kshare_M, htm_share_L=htm_share_L, gt_share_M=gt_share_M,
                  n_emp=n_emp, wbar=wbar)
    ss_old = steady_state_for_policy(theta_N, theta_N2, delta, r, A, theta_G, s_G_old, f_IG,
                                     f_GT, theta_L, mix, alpha_H, f_GC=f_GC, **common)
    nf_IG, nf_GC, nf_GT = (f_IG, f_GC, f_GT) if f_new is None else f_new
    ss_new = steady_state_for_policy(theta_N, theta_N2, delta, r, A, theta_G, s_G_new, nf_IG,
                                     nf_GT, theta_L, mix_new, alpha_H, f_GC=nf_GC, **common)
    ss_old, ss_new = replace(ss_old, habit=habit), replace(ss_new, habit=habit)
    if financing_change is not None and not permanent:
        ss_old = replace(ss_old, tax_mix_d=d)  # the temporary change is financed by C4

    dY = ss_new.Y - ss_old.Y
    dG = ss_new.G - ss_old.G
    multiplier_long_run = dY / dG if abs(dG) > 1e-12 else float("nan")

    if permanent:
        ss_ref = ss_new
        k0 = np.log(ss_old.K / ss_new.K)
        kg0 = np.log(ss_old.KG / ss_new.KG) if ss_new.KG > 0 else 0.0
        u_path = np.zeros((1, 3))
    else:
        ss_ref = ss_old
        k0 = 0.0
        kg0 = 0.0
        u_level = np.array([ss_new.IG - ss_old.IG, ss_new.GC - ss_old.GC,
                            ss_new.GT - ss_old.GT]) / ss_old.G
        u_path = np.vstack([np.tile(u_level, (duration_years, 1)), np.zeros((1, 3))])

    path = simulate_transition(ss_ref, u_path, k0=k0, kg0=kg0, T_sim=T_sim,
                               x0=habit_start(ss_old, ss_ref))

    Y_level_0 = ss_ref.Y * float(np.exp(path.Y[0] / 100.0))
    multiplier_impact = (Y_level_0 - ss_old.Y) / dG if abs(dG) > 1e-12 else float("nan")

    # Re-express every path as a % deviation from ss_old. A level of 0 (hours at the
    # corner) has no % deviation; such a path is shown as 0.
    for field, attr in (("Y", "Y"), ("C", "C"), ("I", "I"), ("K", "K"), ("KG", "KG"),
                        ("N", "N"), ("W", "w"), ("WH", "wH"), ("WM", "wM"), ("WL", "wL"),
                        ("CH", "CH"), ("CM", "CM"), ("CL", "CL"),
                        ("NH", "NH"), ("NM", "NM"), ("NL", "NL")):
        X_ref, X_old = getattr(ss_ref, attr), getattr(ss_old, attr)
        if X_ref > 0 and X_old > 0:
            setattr(path, field, getattr(path, field) + 100.0 * np.log(X_ref / X_old))
        else:
            setattr(path, field, np.zeros_like(path.Y))
    if permanent:
        path.G = np.full_like(path.G, 100.0 * np.log(ss_new.G / ss_old.G))
    else:
        path.G = path.G + 100.0 * np.log(ss_ref.G / ss_old.G)

    return PolicyExperiment(ss_old=ss_old, ss_new=ss_new, path=path,
                            multiplier_long_run=multiplier_long_run,
                            multiplier_impact=multiplier_impact)


# --------------------------------------------------------------------------
# 4. Policy performance: incomes, inequality, and welfare along a path
# --------------------------------------------------------------------------

def household_outcomes(ss: SteadyState, state: np.ndarray) -> dict:
    """Levels of output, prices, and each household type's incomes, consumption, and
    hours along a path. `state` holds the deviations (k, high-income c, u_IG, u_GC,
    u_GT, kg, xlag) from `ss` (see STATE_ROWS), one column per year (TransitionPath.state);
    each year's static block is solved exactly. Incomes are per person: market labor
    and capital income (before tax), and disposable income = the right-hand side of
    each household's budget constraint, net of the lump-sum tax T (spent on
    consumption including the consumption tax, and on investment). Employers' profit pi
    (only with wage-setting employers, else 0) is capital income, owned like capital.
    Low-income households are split into employed (share e_L of them) and unemployed
    (only under a binding minimum wage): labor_Le, income_Le, CL_emp, NL_emp per employed
    and income_Lu, CL_unemp per unemployed household; labor_L, income_L, CL and NL are
    the low-income averages."""
    lam_H, lam_M, lam_L = ss.shares
    h = ss.htm_share
    rows = []
    for k, c, u_IG, u_GC, u_GT, kg, xlag in np.asarray(state).T:
        e = _eval(ss, k, c, (u_IG, u_GC, u_GT), kg, xlag)
        K = ss.K * np.exp(k)
        IG, GC, GT = ss.IG + ss.G * u_IG, ss.GC + ss.G * u_GC, ss.GT + ss.G * u_GT
        tau_k, tau_n = e["tau_k"], e["tau_n"]
        R = ss.theta_K * e["Y"] / K  # rental rate of capital
        KH = (1.0 - ss.kshare_M) * K / lam_H  # capital per high-income household
        KM = ss.kshare_M * K / lam_M          # capital per middle-income household
        T = ss.tax_mix[3] * ss.G + ss.mix_d[3] * (IG + GC + GT - ss.G)
        wH, wM, wL = e["wH"], e["wM"], e["wL"]
        pi = e.get("pi", 0.0)
        e_L, NL_emp = e.get("e_L", 1.0), e.get("NL_emp", e["NL"])
        transfer_L = (1.0 - ss.gt_share_M) * GT / lam_L - T
        rows.append(dict(
            Y=e["Y"], N=e["N"], wH=wH, wM=wM, wL=wL,
            w=ss.theta_N * e["Y"] / e["N"], R=R, tau_k=tau_k, tau_n=tau_n,
            tau_nM=h * tau_n, tau_nL=ss.htm_share_L * tau_n, tau_c=e["p"] - 1.0, T=T,
            G=IG + GC + GT, IG=IG, GC=GC, GT=GT,
            CH=e["CH"], CM=e["CM"], CL=e["CL"], NH=e["NH"], NM=e["NM"], NL=e["NL"],
            labor=ss.theta_N * e["Y"] - pi, capital=R * K + pi,
            labor_H=wH * e["NH"], labor_M=wM * e["NM"], labor_L=wL * e["NL"],
            capital_H=R * KH + (1.0 - ss.kshare_M) * pi / lam_H,
            capital_M=R * KM + ss.kshare_M * pi / lam_M,
            income_H=((1.0 - tau_n) * wH * e["NH"] + (1.0 - tau_k) * R * KH - T
                      + (1.0 - tau_k) * (1.0 - ss.kshare_M) * pi / lam_H),
            income_M=((1.0 - h * tau_n) * wM * e["NM"] + (1.0 - tau_k) * R * KM
                      + ss.gt_share_M * GT / lam_M - T
                      + (1.0 - tau_k) * ss.kshare_M * pi / lam_M),
            income_L=((1.0 - ss.htm_share_L * tau_n) * wL * e["NL"]
                      + (1.0 - ss.gt_share_M) * GT / lam_L - T),
            pi=pi, e_L=e_L, NL_emp=NL_emp,
            CL_emp=e.get("CL_emp", e["CL"]), CL_unemp=transfer_L / e["p"],
            labor_Le=wL * NL_emp,
            income_Le=(1.0 - ss.htm_share_L * tau_n) * wL * NL_emp + transfer_L,
            income_Lu=transfer_L,
            XH_lag=(ss.CH + ss.phi * ss.GC) * np.exp(xlag),
        ))
    out = {key: np.array([row[key] for row in rows]) for key in rows[0]}
    out["shares"] = ss.shares
    out["habit"] = ss.habit
    return out


def gini(shares, incomes) -> np.ndarray:
    """Gini coefficient of a population of groups with the given population shares
    whose members have the given incomes (scalars or arrays, one per group):
    sum_i sum_j s_i*s_j*|y_i - y_j| / (2 * mean income)."""
    mean = sum(s * y for s, y in zip(shares, incomes))
    total = sum(si * sj * np.abs(yi - yj)
                for si, yi in zip(shares, incomes) for sj, yj in zip(shares, incomes))
    return total / (2.0 * mean)


def _has_unemployment(out: dict) -> bool:
    return bool(np.any(np.asarray(out["e_L"]) < 1.0))


def income_groups(out: dict, kind: str) -> tuple:
    """(population shares, incomes) of the household groups in `out` (from
    household_outcomes) for the Gini coefficient; kind is "market" (labor plus capital
    income, before taxes and transfers) or "disposable" (income_H/M/L). With unemployment
    the low-income group is split into employed and unemployed households, whose shares
    lam_L*e_L and lam_L*(1-e_L) may vary by year."""
    lam_H, lam_M, lam_L = out["shares"]
    if kind == "market":
        inc = {"H": out["labor_H"] + out["capital_H"], "M": out["labor_M"] + out["capital_M"],
               "L": out["labor_L"], "Le": out["labor_Le"], "Lu": 0.0 * out["labor_L"]}
    else:
        inc = {"H": out["income_H"], "M": out["income_M"], "L": out["income_L"],
               "Le": out["income_Le"], "Lu": out["income_Lu"]}
    if not _has_unemployment(out):
        return (lam_H, lam_M, lam_L), [inc["H"], inc["M"], inc["L"]]
    e = np.asarray(out["e_L"])
    return ((lam_H, lam_M, lam_L * e, lam_L * (1.0 - e)),
            [inc["H"], inc["M"], inc["Le"], inc["Lu"]])


def gini_of(out: dict, kind: str) -> np.ndarray:
    """Gini coefficient of market or disposable income (see income_groups) along `out`."""
    return gini(*income_groups(out, kind))


def period_utility(C, N, GC, theta_L: float, phi: float):
    """u = ln(C + phi*GC) + theta_L*ln(1-N), the same for every household type."""
    return np.log(C + phi * GC) + theta_L * np.log(1.0 - N)


def type_utility(out: dict, i: str, theta_L: float, phi: float):
    """Average period utility of household type i ("H", "M", "L") along `out` (from
    household_outcomes). Low-income households under a binding minimum wage average
    over the employed (share e_L) and the unemployed (no work, consumption CL_unemp).
    High-income households' habit enters as in the module's docstring."""
    if i == "H" and out["habit"] > 0:
        eta, X, X_lag = out["habit"], out["CH"] + phi * out["GC"], out["XH_lag"]
        return ((1.0 - eta) * np.log((X - eta * X_lag) / (1.0 - eta)) + eta * np.log(X_lag)
                + theta_L * np.log(1.0 - out["NH"]))
    if i != "L" or not _has_unemployment(out):
        return period_utility(out["C" + i], out["N" + i], out["GC"], theta_L, phi)
    e = np.asarray(out["e_L"])
    u_emp = period_utility(out["CL_emp"], out["NL_emp"], out["GC"], theta_L, phi)
    u_unemp = np.log(np.where(e < 1.0, out["CL_unemp"] + phi * out["GC"], 1.0))
    return np.where(e < 1.0, e * u_emp + (1.0 - e) * u_unemp, u_emp)


WELFARE_LAST_YEAR = 100  # welfare sums years 0..100, then holds year 100 forever


def _welfare_types(bench: dict, out: dict) -> list:
    """Household types present (population share above 0) in both economies."""
    return [i for i, sb, so in zip(TYPES, bench["shares"], out["shares"]) if sb > 0 and so > 0]


def welfare_gains(bench: dict, out: dict, beta: float, theta_L: float, phi: float,
                  long_run: bool = False, last_year: int = WELFARE_LAST_YEAR) -> dict:
    """Consumption-equivalent welfare gains, in %, of the path `out` relative to staying
    at the steady state `bench` forever (both from `household_outcomes`, `bench` with a
    single column): the permanent % change in benchmark private consumption that would
    give a household the same lifetime utility as the path. Lifetime utility discounts
    with beta, sums years 0 to `last_year`, and holds year `last_year` forever after;
    long_run=True uses year `last_year` only (steady state vs steady state). Returns
    gains for each household type "H", "M", "L" present in both economies, and "all":
    one common % change for everyone that gives the same population-weighted (with
    out's shares) lifetime utility."""
    def avg_u(i):  # (1-beta) * lifetime utility, i.e. its per-year equivalent
        u = type_utility(out, i, theta_L, phi)[:last_year + 1]
        if long_run:
            return u[-1]
        disc = beta ** np.arange(len(u))
        return (1.0 - beta) * np.sum(disc * u) + beta ** len(u) * u[-1]

    target = {i: avg_u(i) for i in _welfare_types(bench, out)}
    gains = consumption_equivalent(bench, target, out["shares"], theta_L, phi)
    return {k: float(v) for k, v in gains.items()}


def period_welfare_gains(bench: dict, out: dict, theta_L: float, phi: float) -> dict:
    """Each year's utility along the path `out` as a consumption-equivalent % gain over
    the steady state `bench`: the % change in benchmark private consumption that gives
    the same utility as that year. Same conversion as welfare_gains, year by year."""
    target = {i: type_utility(out, i, theta_L, phi) for i in _welfare_types(bench, out)}
    return consumption_equivalent(bench, target, out["shares"], theta_L, phi)


def consumption_equivalent(bench: dict, target: dict, shares, theta_L: float,
                           phi: float) -> dict:
    """Converts per-year utility levels `target` (keyed by household type "H", "M", "L";
    scalars or arrays) into % changes in `bench`'s private consumption giving the same
    utility, plus "all": one common % change for everyone giving the same
    population-weighted (with `shares`, over the types in `target`) utility."""
    weight = dict(zip(TYPES, shares))
    total = sum(weight[i] for i in target)

    unemp_L = _has_unemployment(bench)

    def bench_u(i, mu):
        if i == "L" and unemp_L:  # every low-income household's consumption scaled by 1+mu
            e = bench["e_L"][0]
            return (e * period_utility(bench["CL_emp"][0] * (1.0 + mu), bench["NL_emp"][0],
                                       bench["GC"][0], theta_L, phi)
                    + (1.0 - e) * np.log(bench["CL_unemp"][0] * (1.0 + mu)
                                         + phi * bench["GC"][0]))
        return period_utility(bench["C" + i][0] * (1.0 + mu), bench["N" + i][0],
                              bench["GC"][0], theta_L, phi)

    def bisect(excess, shape):
        # Bisection on every element at once; a year with no valid allocation stays nan.
        lo, hi = np.full(shape, -1.0 + 1e-12), np.ones(shape)
        while np.any(excess(hi) < 0):
            hi = np.where(excess(hi) < 0, 2.0 * hi, hi)
        for _ in range(200):
            mid = 0.5 * (lo + hi)
            below = excess(mid) < 0
            lo, hi = np.where(below, mid, lo), np.where(below, hi, mid)
        return 100.0 * 0.5 * (lo + hi)

    gains = {}
    for i, u in target.items():
        if i == "L" and unemp_L:
            u = np.asarray(u, dtype=float)
            gains[i] = np.where(np.isfinite(u),
                                bisect(lambda mu: bench_u("L", mu) - u, u.shape), np.nan)
            continue
        x = np.exp(u - theta_L * np.log(1.0 - bench["N" + i][0])) - phi * bench["GC"][0]
        gains[i] = 100.0 * (x / bench["C" + i][0] - 1.0)

    goal = np.asarray(sum(weight[i] * target[i] for i in target) / total, dtype=float)

    def excess(mu):
        return sum(weight[i] * bench_u(i, mu) for i in target) / total - goal

    gains["all"] = np.where(np.isfinite(goal), bisect(excess, goal.shape), np.nan)
    return gains
