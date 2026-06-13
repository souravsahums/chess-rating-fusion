# Derivation and Proof — `chess-rating-fusion`

A mathematically derived formula that fuses up to three rating sources (FIDE, Chess.com, Lichess) into a single number on a common scale (FIDE), with a principled fallback when one or more ratings are missing.

This document is the reference for the implementation in [`src/chess_rating_fusion/`](../src/chess_rating_fusion/). See [citations.md](citations.md) for sources.

---

## 1. Problem statement

Each rating system is a **noisy measurement** of an unobservable latent quantity — the player's true playing strength $\theta$. The three systems differ in:

1. **Scale.** Lichess and Chess.com use Glicko / Glicko-2 [Glickman, 1995; 2012] with different starting points and inflation than FIDE Elo [FIDE Handbook B.02].
2. **Precision.** A fresh account with 10 games is far less reliable than a 500-game account; Glicko exposes this directly via the Rating Deviation (RD).
3. **Availability.** Many players have only one or two of the three.

We want a single estimator $\hat\theta$ that is:

- **Unbiased** on the FIDE scale once each source is calibrated.
- **Minimum-variance** among linear combinations (BLUE — Best Linear Unbiased Estimator).
- **Well-defined** when one or more inputs are missing.

---

## 2. Measurement model

Let $\theta$ be the latent skill expressed on the **FIDE scale**. Each observed rating is modelled as an affine measurement plus Gaussian noise:

$$
\begin{aligned}
R_F &= \theta + \varepsilon_F, & \varepsilon_F &\sim \mathcal N(0,\, \sigma_F^2) \\
R_C &= \alpha_C + \beta_C\,\theta + \varepsilon_C, & \varepsilon_C &\sim \mathcal N(0,\, \sigma_C^2) \\
R_L &= \alpha_L + \beta_L\,\theta + \varepsilon_L, & \varepsilon_L &\sim \mathcal N(0,\, \sigma_L^2)
\end{aligned}
$$

The calibration constants $(\alpha_C,\beta_C)$ and $(\alpha_L,\beta_L)$ map FIDE → source and are estimated **once, offline**, from a population of players with ratings on multiple sites (linear regression).

### 2.1 Calibrated (FIDE-equivalent) estimates

Invert each measurement:

$$
\hat\theta_F = R_F, \qquad
\hat\theta_C = \frac{R_C - \alpha_C}{\beta_C}, \qquad
\hat\theta_L = \frac{R_L - \alpha_L}{\beta_L}.
$$

By the affine-transform rule for variances:

$$
\tau_F^2 = \sigma_F^2, \qquad
\tau_C^2 = \frac{\sigma_C^2}{\beta_C^2}, \qquad
\tau_L^2 = \frac{\sigma_L^2}{\beta_L^2}.
$$

So we now have three independent unbiased Gaussian estimates $\hat\theta_i \sim \mathcal N(\theta, \tau_i^2)$ of the same quantity $\theta$.

---

## 3. Derivation of the unified estimator (proof)

### 3.1 Maximum-likelihood / BLUE derivation

The joint log-likelihood of the (independent) observations as a function of $\theta$ is

$$
\ell(\theta) \;=\; -\tfrac{1}{2}\sum_{i\in S} \frac{(\hat\theta_i - \theta)^2}{\tau_i^2} \;+\; \text{const},
$$

where $S \subseteq \{F,C,L\}$ is the set of rating sources that are actually present.

Setting $\dfrac{d\ell}{d\theta} = 0$:

$$
\sum_{i\in S} \frac{\hat\theta_i - \theta}{\tau_i^2} = 0
\;\Longrightarrow\;
\boxed{\;\hat\theta_{\text{MLE}} \;=\; \frac{\sum_{i\in S} w_i\,\hat\theta_i}{\sum_{i\in S} w_i}, \quad w_i = \frac{1}{\tau_i^2}.\;}
$$

This is the **inverse-variance weighted mean** [Cochran, 1937; DerSimonian & Laird, 1986].

**Variance of the estimator** (independence of the $\hat\theta_i$):

$$
\operatorname{Var}(\hat\theta_{\text{MLE}}) \;=\; \frac{1}{\sum_{i\in S} w_i}.
$$

**Optimality (Gauss–Markov / BLUE).** Among all linear unbiased estimators $\tilde\theta = \sum c_i \hat\theta_i$ with $\sum c_i = 1$, the variance $\sum c_i^2 \tau_i^2$ is minimised, subject to that constraint, exactly at $c_i \propto 1/\tau_i^2$. Lagrange-multiplier proof:

Minimise $\sum c_i^2 \tau_i^2 - 2\lambda\!\left(\sum c_i - 1\right)$. Setting $\partial/\partial c_i = 0$ gives $c_i = \lambda/\tau_i^2$. Imposing $\sum c_i = 1$ yields $\lambda = 1/\sum (1/\tau_i^2)$, hence

$$
c_i \;=\; \frac{1/\tau_i^2}{\sum_j 1/\tau_j^2}.\qquad\blacksquare
$$

So the inverse-variance mean is simultaneously the MLE *and* the BLUE [Gauss, 1823; Markov, 1900; Rao, 1973, §4a]. Under Gaussian noise it is also the **MVUE** (the Cramér–Rao bound is attained — see Rao, 1973, §5a).

### 3.2 Bayesian extension — handles missing ratings

Place a prior on $\theta$ representing the population of players:

$$
\theta \;\sim\; \mathcal N(\mu_0,\, \sigma_0^2),
$$

with $\mu_0$ the population mean (default $\mu_0 = 1500$ on the FIDE scale) and $\sigma_0$ wide enough to cover the realistic range (default $\sigma_0 = 350$, so $\pm 2\sigma$ covers ~800–2200).

Because Gaussian × Gaussian conjugacy gives a Gaussian posterior [DeGroot, 1970, §9.5; Murphy, 2007], with $|S|$ independent observations the posterior is

$$
\theta \mid \{\hat\theta_i\}_{i\in S} \;\sim\; \mathcal N(\mu_{\text{post}},\, \sigma_{\text{post}}^2),
$$

with **precision-form** updates (precision = $1/\text{variance}$):

$$
\boxed{\;
\frac{1}{\sigma_{\text{post}}^2} \;=\; \frac{1}{\sigma_0^2} + \sum_{i\in S} \frac{1}{\tau_i^2}, \qquad
\mu_{\text{post}} \;=\; \sigma_{\text{post}}^2 \left(\frac{\mu_0}{\sigma_0^2} + \sum_{i\in S} \frac{\hat\theta_i}{\tau_i^2}\right).
\;}
$$

**Why this is the right object.** It is the posterior mean, which is the **MMSE estimator** of $\theta$ (minimises expected squared error — Lehmann & Casella, 1998, §4.1). It also degenerates gracefully:

| Case | Result |
|---|---|
| All three ratings present, $\sigma_0 \to \infty$ | Reduces to the inverse-variance mean of §3.1 |
| Only one rating present | Posterior is a **shrinkage** of $\hat\theta_i$ toward $\mu_0$, weighted by precision |
| **No ratings present** ($S = \varnothing$) | Posterior = prior: $\mu_{\text{post}} = \mu_0$, $\sigma_{\text{post}} = \sigma_0$ |

This is the principled answer to *"what base rating do we give a player with no data?"* — it is **whatever the prior says**, with the prior's full uncertainty attached.

---

## 4. The unified rating formula

$$
\boxed{\;
R_{\text{unified}}
\;=\;
\dfrac{
\dfrac{\mu_0}{\sigma_0^2}
\;+\; \mathbb{1}_F\,\dfrac{R_F}{\sigma_F^2}
\;+\; \mathbb{1}_C\,\dfrac{(R_C-\alpha_C)/\beta_C}{\sigma_C^2/\beta_C^2}
\;+\; \mathbb{1}_L\,\dfrac{(R_L-\alpha_L)/\beta_L}{\sigma_L^2/\beta_L^2}
}{
\dfrac{1}{\sigma_0^2}
\;+\; \dfrac{\mathbb{1}_F}{\sigma_F^2}
\;+\; \dfrac{\mathbb{1}_C\,\beta_C^2}{\sigma_C^2}
\;+\; \dfrac{\mathbb{1}_L\,\beta_L^2}{\sigma_L^2}
}
\;}
$$

with the posterior 1-sigma uncertainty

$$
\sigma_{\text{unified}} \;=\; \left(\frac{1}{\sigma_0^2} + \frac{\mathbb{1}_F}{\sigma_F^2} + \frac{\mathbb{1}_C\,\beta_C^2}{\sigma_C^2} + \frac{\mathbb{1}_L\,\beta_L^2}{\sigma_L^2}\right)^{-1/2}.
$$

$\mathbb{1}_X$ is 1 if rating $X$ is available, 0 otherwise.

This formula is exactly what `chess_rating_fusion.fuse()` computes — see [`src/chess_rating_fusion/fusion.py`](../src/chess_rating_fusion/fusion.py).

---

## 5. Choosing the constants in practice

These are **defaults**; replace them with values fitted from a dataset of players that hold ratings on multiple sites for the time control you care about. Don't mix time controls across sources.

### 5.1 Calibration (slope $\beta$ and intercept $\alpha$)

Published community regressions are roughly linear in the 1200–2400 FIDE band. The package ships these defaults:

| Time control | $(\alpha_C,\beta_C)$ Chess.com | $(\alpha_L,\beta_L)$ Lichess |
|---|---|---|
| Bullet    | $(150, 1)$ | $(400, 1)$ |
| Blitz     | $(120, 1)$ | $(350, 1)$ |
| Rapid     | $(100, 1)$ | $(250, 1)$ |
| Classical | $( 50, 1)$ | $(200, 1)$ |

For higher fidelity, replace the affine model with a piecewise or isotonic fit per rating bucket — the rest of the derivation is unchanged.

### 5.2 Per-source measurement noise $\sigma_i$

Use what each system tells you:

- **FIDE.** No published RD. Use the bracketed K-factor as a proxy or a fixed value per bracket: $\sigma_F \in [40, 80]$.
- **Chess.com.** Internally Glicko (and Glicko-2 since 2014). The public profile/API exposes RD. Use $\sigma_C \approx \text{RD}$; if unavailable, $\sigma_C \approx 60$–$80$ for 100+ rated games.
- **Lichess.** Glicko-2 RD is exposed directly on every profile and in `/api/user/{username}`. **Use it.** Typical settled accounts: $\sigma_L \approx 45$–$70$. A `?` next to the rating means RD $\ge 110$ — treat such ratings as very low-precision.

### 5.3 Prior

For an adult casual/club player population on FIDE scale:

$$
\mu_0 = 1500, \qquad \sigma_0 = 350.
$$

For a junior-tournament population, lower $\mu_0$; for a titled-player population, raise it.

---

## 6. Behaviour on each input pattern

Let $w_i = 1/\tau_i^2$ and $w_0 = 1/\sigma_0^2$.

| Available ratings | Formula collapses to |
|---|---|
| F, C, L | $\dfrac{w_0\mu_0 + w_F\hat\theta_F + w_C\hat\theta_C + w_L\hat\theta_L}{w_0+w_F+w_C+w_L}$ |
| F, C | $\dfrac{w_0\mu_0 + w_F\hat\theta_F + w_C\hat\theta_C}{w_0+w_F+w_C}$ |
| F, L | $\dfrac{w_0\mu_0 + w_F\hat\theta_F + w_L\hat\theta_L}{w_0+w_F+w_L}$ |
| C, L | $\dfrac{w_0\mu_0 + w_C\hat\theta_C + w_L\hat\theta_L}{w_0+w_C+w_L}$ |
| Only F | $\dfrac{w_0\mu_0 + w_F\hat\theta_F}{w_0+w_F}$  (shrinkage to prior) |
| Only C | $\dfrac{w_0\mu_0 + w_C\hat\theta_C}{w_0+w_C}$ |
| Only L | $\dfrac{w_0\mu_0 + w_L\hat\theta_L}{w_0+w_L}$ |
| **None** | $\mu_0$  (the base rating) |

The "base rating" for a brand-new player is therefore not a hack — it is the prior mean $\mu_0$, and the formula automatically transitions from it to the data-driven estimate as ratings appear.

---

## 7. Worked example

A player has:
- FIDE Rapid $R_F = 1820$, settled (use $\sigma_F = 60$).
- Chess.com Rapid $R_C = 1950$, RD $= 55$ ($\sigma_C = 55$).
- Lichess Rapid $R_L = 2100$, RD $= 50$ ($\sigma_L = 50$).
- Calibration: $(\alpha_C,\beta_C) = (100,1)$, $(\alpha_L,\beta_L) = (250,1)$.
- Prior: $\mu_0 = 1500$, $\sigma_0 = 350$.

**Calibrated FIDE-equivalent estimates:**

$$
\hat\theta_F = 1820,\quad
\hat\theta_C = \tfrac{1950 - 100}{1} = 1850,\quad
\hat\theta_L = \tfrac{2100 - 250}{1} = 1850.
$$

**Precisions:**

$$
w_F = \tfrac{1}{60^2} = 2.78\!\times\!10^{-4},\quad
w_C = \tfrac{1}{55^2} = 3.31\!\times\!10^{-4},\quad
w_L = \tfrac{1}{50^2} = 4.00\!\times\!10^{-4},
$$

$$
w_0 = \tfrac{1}{350^2} = 8.16\!\times\!10^{-6}.
$$

**Posterior:**

$$
\sigma_{\text{unified}}^2 = \tfrac{1}{w_0 + w_F + w_C + w_L} \approx 983.6,
\quad \sigma_{\text{unified}} \approx 31.36.
$$

$$
R_{\text{unified}} = 983.6 \cdot \bigl(w_0\cdot 1500 + w_F\cdot 1820 + w_C\cdot 1850 + w_L\cdot 1850\bigr) \approx 1838.95.
$$

So the unified rating is **$\approx 1839 \pm 31$ on the FIDE scale**, dominated by the two most precise sources (Lichess and Chess.com), with only a tiny pull from the wide prior.

This is the regression test [`test_docs_worked_example_matches_proof`](../tests/test_fusion.py) in the test suite.

---

## 8. Reference implementation (high-level)

```python
import math
from dataclasses import dataclass

@dataclass
class Rating:
    value: float | None
    sigma: float | None

CALIB = {
    "F": (0.0,   1.0),
    "C": (100.0, 1.0),   # Chess.com Rapid
    "L": (250.0, 1.0),   # Lichess Rapid
}
PRIOR_MU    = 1500.0
PRIOR_SIGMA = 350.0

def unified_rating(ratings: dict[str, Rating]) -> tuple[float, float]:
    w_sum  = 1.0 / PRIOR_SIGMA**2
    wx_sum = PRIOR_MU / PRIOR_SIGMA**2
    for key, r in ratings.items():
        if r.value is None or r.sigma is None:
            continue
        alpha, beta = CALIB[key]
        theta_hat = (r.value - alpha) / beta
        tau2      = (r.sigma ** 2) / (beta ** 2)
        w         = 1.0 / tau2
        w_sum    += w
        wx_sum   += w * theta_hat
    return wx_sum / w_sum, math.sqrt(1.0 / w_sum)
```

The full implementation in [`src/chess_rating_fusion/fusion.py`](../src/chess_rating_fusion/fusion.py) adds: input validation, per-time-control defaults, warnings for missing-sigma and provisional ratings, calibration overrides, and a richer return type with per-source contributions.

---

## 9. Caveats

- The Gaussian-noise assumption is an approximation; rating distributions have heavier tails. Outlier-robust extensions: use a Student-$t$ likelihood (closed form via EM — Lange et al., 1989) or Huberised weights (Huber, 1964).
- Calibration is **time-control specific**. Don't average a Lichess Bullet rating with a FIDE Classical rating. The package enforces this by requiring a single `TimeControl` per call.
- Inflation drifts over time. Re-fit $(\alpha,\beta)$ at least yearly.
- If you have access to a player's **rating history** rather than a single number, you can sharpen $\sigma_i$ further (Kalman/Glicko-2 style temporal smoothing — Glickman, 2012), but that is outside the scope of this single-shot estimator.

---

See [citations.md](citations.md) for the full bibliography.
