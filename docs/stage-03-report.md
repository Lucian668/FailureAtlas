# Stage 03 — Live discovery labs / 实时探索实验室

## Scope
Preserve the Stage 02 registry, 187 recorded configurations and 400 Euler phase cells. Add two experiments (FA-DYN-0001 and FA-DYN-0002) and a live workbench for existing FA-OPT-0002. These are currently separate browser kernels rather than new entries in the Python schema. All new controls and evidence descriptions are bilingual and use the shared `failureatlas.language` preference.

## Mathematical evidence
* Newton: for f(z)=z³−1, the exact recurrence away from zero is (2z+1/z²)/3. A pixel represents its center in a square initial-value domain. A root is assigned only within 1e−7 Euclidean distance. Finite iteration limit 10–100; nonfinite/near-singular iterates and other unresolved inputs are grouped as unresolved, not certified divergent. Default 360×360=129,600 initial points. Conjugate roots use symmetric colors and symmetric pixel counts (up to numerical resolution).
* Logistic: x_{k+1}=r x_k(1−x_k); initial x=.371. Diagram: 660 equally spaced r values in [2.5,4], burn-in 600, 160 points each. Finite-time Lyapunov estimate averages log |r(1−2x_k)| for 1000 steps after 600 transient steps, at selected r. If a derivative is exactly zero, return negative infinity. Positive estimates alone do not establish chaos. At r=2.8 the stable fixed point is 1−1/r and derivative 2−r, so log(.8)=−.22314355; numerical check agrees.
* Coins: exact dynamic programming and ascending amount enumeration, bound 1–10,000, 1–50 positive safe-integer denominations including 1. For {1,3,4}, n*=6, greedy 4+1+1 versus optimum 3+3. No witness within a bound is not proof of global canonicity.

## Local verification
- Python: 20 tests, canonical atlas generation and verification, JSON Schema validation.
- Node: 6 tests, including exact roots, singular point, conjugate symmetry, fixed-point exponent, zero derivative, minimal counterexample, validation.
- Chromium: offline exact-source DOM integration for both the original atlas and the new labs; live input and language-state checks, no page errors, mobile width. HTTP hosting and cross-browser verification remain outstanding.
- Screenshots are actual Chromium outputs. Computation is local, no service credentials or personal data required.

## Deferred work
Two-dimensional certified/adaptive search, unified plugin registry, evidence graph, browser accessibility audit, and cross-language kernel parity testing. Deployment status must be verified separately; local checks do not establish hosted availability.
