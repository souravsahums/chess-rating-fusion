# Citations

The math in this package is classical; what is novel is the application to chess rating fusion across platforms. Below are the primary sources for each component of the derivation, plus the empirical sources for the default calibration constants.

---

## 1. Rating systems

### FIDE Elo
- **FIDE Handbook B.02 — FIDE Rating Regulations** (current edition).
  <https://handbook.fide.com/chapter/B022017>
- **Elo, A. E.** (1978). *The Rating of Chessplayers, Past and Present.* Arco Publishing.

### Glicko / Glicko-2
- **Glickman, M. E.** (1995). The Glicko system. Boston University.
  <http://www.glicko.net/glicko/glicko.pdf>
- **Glickman, M. E.** (2012). Example of the Glicko-2 system. Boston University.
  <http://www.glicko.net/glicko/glicko2.pdf>
- **Glickman, M. E.** (1999). Parameter estimation in large dynamic paired comparison experiments. *Journal of the Royal Statistical Society: Series C (Applied Statistics)*, 48(3), 377–394.

### Chess.com rating system
- Chess.com — *Chess.com Ratings.* <https://support.chess.com/en/articles/8569091-chess-com-ratings>
  (States that Chess.com Live uses Glicko, Daily uses Glicko-2.)

### Lichess rating system
- Lichess — *Lichess Ratings.* <https://lichess.org/page/rating-systems>
  (States that all Lichess ratings are Glicko-2, with the RD shown on every profile and exposed by the API.)
- Lichess API reference. <https://lichess.org/api>

---

## 2. Cross-platform rating comparisons (defaults for $\alpha, \beta$)

There is no single authoritative regression. The defaults in `chess_rating_fusion/calibration.py` are consensus values from the following long-running community sources, cross-checked against each other:

- **Lichess FAQ** — *"What about my Lichess rating compared to others?"*
  <https://lichess.org/faq#rating-comparison>
  (Notes that Lichess ratings run hotter than FIDE; the gap widens at faster time controls.)
- **Chess.com Forums & Help — Rating comparison threads** (community-maintained
  conversion tables, e.g. <https://www.chess.com/article/view/chess-ratings---how-they-work>).
- **r/chess rating-comparison megathreads**, regularly updated, e.g.
  <https://www.reddit.com/r/chess/comments/qewqtq/the_difference_between_fide_chesscom_and_lichess/>
  (typical values: FIDE Rapid ≈ Chess.com Rapid − 100, FIDE Rapid ≈ Lichess Rapid − 250).
- **Sonas, J.** (2002). *The Sonas Rating Formula — Better than Elo?* ChessBase.
  <https://en.chessbase.com/post/the-sonas-rating-formula-better-than-elo->
- **Universal Rating System (URS)** — Maxime Rischard & Jeff Sonas, used by the
  Grand Chess Tour. Combines a player's Classical / Rapid / Blitz FIDE ratings
  into one. Spirit-precursor to this package, but stays inside FIDE.
  <https://universalrating.com/>

---

## 3. Inverse-variance weighting / meta-analysis

The §3.1 formula is textbook **fixed-effect meta-analysis**:

- **Cochran, W. G.** (1937). Problems arising in the analysis of a series of similar experiments. *Journal of the Royal Statistical Society*, 4(1), 102–118.
  (Earliest formal statement of the inverse-variance weighted mean.)
- **DerSimonian, R., & Laird, N.** (1986). Meta-analysis in clinical trials. *Controlled Clinical Trials*, 7(3), 177–188.
  (The standard reference for inverse-variance combination of independent estimates.)
- **Hartung, J., Knapp, G., & Sinha, B. K.** (2008). *Statistical Meta-Analysis with Applications.* Wiley.

---

## 4. Gauss–Markov / BLUE optimality

The §3.1 proof that inverse-variance weights minimise variance among linear unbiased combinations is a special case of the Gauss–Markov theorem:

- **Gauss, C. F.** (1823). *Theoria combinationis observationum erroribus minimis obnoxiae.* (Reprinted in *Werke*, vol. 4.)
- **Markov, A. A.** (1900). *Wahrscheinlichkeitsrechnung.* (German translation, Teubner.)
- **Rao, C. R.** (1973). *Linear Statistical Inference and Its Applications* (2nd ed.). Wiley. (§4a — Gauss–Markov; §5a — Cramér–Rao bound for the Gaussian case.)
- **Lehmann, E. L., & Casella, G.** (1998). *Theory of Point Estimation* (2nd ed.). Springer. (§4.1 — MMSE estimators.)

---

## 5. Gaussian–Gaussian conjugacy (the Bayesian extension, §3.2)

The closed-form posterior for a Gaussian likelihood with a Gaussian prior is one of the oldest results in Bayesian statistics:

- **DeGroot, M. H.** (1970). *Optimal Statistical Decisions.* McGraw-Hill. (§9.5 — Gaussian–Gaussian updates in precision form.)
- **Murphy, K. P.** (2007). *Conjugate Bayesian analysis of the Gaussian distribution.* Technical note, University of British Columbia.
  <https://www.cs.ubc.ca/~murphyk/Papers/bayesGauss.pdf>
- **Gelman, A., Carlin, J. B., Stern, H. S., Dunson, D. B., Vehtari, A., & Rubin, D. B.** (2013). *Bayesian Data Analysis* (3rd ed.). CRC Press. (§2.5 — normal model with known variance.)

---

## 6. Related work — latent-skill rating models

While this package fuses *existing* ratings rather than computing ratings from games directly, the latent-skill philosophy is shared with:

- **Herbrich, R., Minka, T., & Graepel, T.** (2007). *TrueSkill™: A Bayesian Skill Rating System.* In *Advances in Neural Information Processing Systems 19* (pp. 569–576). MIT Press.
- **Coulom, R.** (2008). Whole-history rating: A Bayesian rating system for players of time-varying strength. In *Computers and Games* (Lecture Notes in Computer Science, vol. 5131, pp. 113–124). Springer.
- **Weng, R. C., & Lin, C.-J.** (2011). A Bayesian approximation method for online ranking. *Journal of Machine Learning Research*, 12, 267–300.

---

## 7. Robustness / heavy-tailed alternatives (§9 caveats)

If you suspect the Gaussian-noise assumption is too tight (e.g. one source is clearly wrong), swap it for one of:

- **Huber, P. J.** (1964). Robust estimation of a location parameter. *Annals of Mathematical Statistics*, 35(1), 73–101.
- **Lange, K. L., Little, R. J. A., & Taylor, J. M. G.** (1989). Robust statistical modeling using the t distribution. *Journal of the American Statistical Association*, 84(408), 881–896.

---

## 8. Software references

- **NumPy / SciPy** — the formula is closed-form so no numerical libraries are needed at runtime. For dataset-level fitting of $(\alpha, \beta)$ a least-squares regression from `numpy.polyfit` or `scipy.stats.linregress` is sufficient.
- **Hypothesis** — Maclver, D. R., et al. <https://hypothesis.readthedocs.io/> (used for the property-based tests).

---

## Citation of this package

If you use `chess-rating-fusion` in academic work, please cite:

```bibtex
@software{sahu_chess_rating_fusion_2026,
  author = {Sahu, Sourav},
  title  = {chess-rating-fusion: Bayesian inverse-variance fusion of FIDE,
            Chess.com and Lichess ratings},
  year   = {2026},
  url    = {https://github.com/souravsahums/chess-rating-fusion},
  version= {0.1.0},
}
```
