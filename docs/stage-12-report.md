# Stage 12 / Certificate Studio

## Scope and motivation

The previous release provided predefined demonstrations and four research templates. This release adds a tool that accepts a user's own sparse quadratic margin on the normalized cube `[0,1]^d`, for `2 <= d <= 6`. It is a research prototype, not engineering safety approval. Integer coefficients in [-100,100], unique constant/linear/quadratic monomials, dyadic grid depth 1–8, and at most 16,001 box evaluations per strategy are deliberately enforced. Multiplying a rational polynomial by a common positive denominator preserves its signs if the resulting coefficients fit the allowed range. Physical parameters must first be normalized; volume is not a probability without a distribution assumption. Model fitting, arbitrary black-box functions and physical validation are out of scope.

## Exact enclosures

Write `g(x)=a0+sum b_i x_i+sum_{i<=j} a_ij x_i x_j`. For a dyadic box Q with grid endpoints `l_i/D,u_i/D`, D=2^depth, the natural interval uses termwise extrema (coordinates are nonnegative). The centered expansion is exact: `g(c+h)=g(c)+grad(g)(c)^T h+sum a_ij h_i h_j`, where c is the midpoint and |h_i|<=r_i. The linear contribution is bounded by ±sum |grad_i(c)|r_i; off-diagonal remainders by ±|a_ij|r_i r_j; diagonal remainders by min/max(0,a_ii r_i^2). Intersect this enclosure with the natural interval. All bounds are integers scaled by 4D²; no floating-point interval rounding is used. With the imposed limits every JS bound is well within the safe integer range and total volume in grid units is at most 2^48.

Compare three deterministic methods: natural/longest side, centered intersection/longest side, centered intersection/sensitivity split. All refine largest-volume unknown boxes first; tie-break by insertion order. The sensitivity score is width times an upper bound on |partial_i g|, with longest side then axis index as tie-breakers. Split only if width exceeds one grid unit. A negative upper bound certifies a whole safe box; a positive lower bound certifies a whole failure box; everything else stays unresolved. Termination is budget or resolution/certification, and the closed-box boundaries are measure zero. For volume and section ownership use disjoint interiors (half-open indexing except the domain endpoint). The methods are standard interval and Taylor techniques combined in a particular implementation; no claim of algorithmic novelty or universal superiority is made.

The distance target is `r*=inf{||x-p||_inf: g(x)>=0,x in [0,1]^d}`, with the infimum of an empty set +infinity. Minimum distance from p to the union of all not-certified-safe boxes is a valid lower bound, since that union contains every nonnegative point. A center of a certified-positive box is a witness giving an upper bound. An absent finite upper bound is not a claim that failure is impossible. If all boxes are certified safe the nonnegative set is empty. The point and distance bounds are exported and independently replayed.

## Fixed synthetic benchmarks

Depth 7; at most 4,097 evaluations per method. Percentages refer to unresolved normalized volume, not empirical failure probability. Parenthetical counts are actual box evaluations.

| Model | Natural | Centered | Sensitivity |
|---|---:|---:|---:|
| Coupled margin, 3D | 29.7363% (4097) | 7.7637% (4097) | 6.7780% (4097) |
| Tangency, 3D | 10.9375% (4097) | 0.024414% (2535) | 0.024414% (1095) |
| Linear margin, 4D | 29.1138% (4097) | 29.1138% (4097) | 24.4629% (4097) |

Coupled: `-1+4x1^2+4x2^2-7x1*x2+2x3`; tangent: `(2x1-1)^2+x2^2`; linear: `-3+2x1+x2+3x3-x4`. In the first model the selected point `(0.25,0.25,0.25)` has `0.09375 <= r* <= 0.171875`; positive witness `(0.15625,0.421875,0.40625)`. These are exact dyadic bounds, not exact radius. Equal budget is not equal runtime. The examples demonstrate useful behavior and are not an independent benchmark or proof of better performance. Future work must test adversarial coefficients, rotated domains, alternative enclosure schemes and calibrated real-world models.

## Interface and evidence

Certificate Studio is now a primary homepage entry and a live-lab entry. Three-column workbench: term editor, interactive section and convergence plot, certificate and selected-point distance. Model edits invalidate export until rerun. The browser supports model/report JSON import (recompute, no trust in imported conclusions), strategy switching, zoom, point selection via mouse/keyboard, fixed-coordinate sliders, chart legend controls, CSV, LaTeX and full evidence export. Dynamic polynomial markup is generated as MathML from validated structured terms, and fixed explanatory formulas are compiled from LaTeX by MathJax. No arbitrary input is interpreted as HTML or code. Existing 17 curated experiments and graph unchanged; this is a reusable tool, not an extra preconfigured experiment.

## Reproduction

```
python -m failureatlas.certify --proposal model.json > certificate.json
python -m failureatlas.certify --verify certificate.json
python -m unittest discover -s tests -v
node --test tests/*.cjs
npm run math:check
```

Tests: 70 Python and 43 Node passed locally; 35 LaTeX formulas verified, old atlas rebuild/verify and directory/schema checks passed. New offline Chromium smoke test passed with export replay. Each of the eight prior browser scripts printed PASS in a batch, but the enclosing process timed out before a normal exit was recorded. No claim of hosted HTTP or Safari/Firefox validation. UI is a pilot design for the new tool; remaining pages are not yet rebuilt in this design.
