# Stage 04 — Certified two-dimensional boundary explorer / 二维认证边界探索

## Mathematical contract
Normalize the domain to [0,1]². Let N=2^d, with 0≤d≤10, and encode each closed quadtree box by integer lower corner (x,y) and integer width w. Bounds are extrema of an integer-scaled continuous score on that box; the score is negative in the reliable region and positive in the failure region. Certify a box only when its upper bound is strictly negative or its lower bound strictly positive. Otherwise retain it as unknown unless further subdivision is possible. In particular, a zero is never certified as either strict class.

For Euler, h=1/4+2u, λ=1/2+4v. Since both are positive, the asymptotic-stability criterion is λh<2. The numerator of 8N²(λh−2) at a lattice point is (N+8x)(N+8y)−16N². Monotonicity gives exact extrema at the lower-left and upper-right corners. The circular reference model has g=16[(u−1/2)²+(v−1/2)²]−1; N²g=4[(2x−N)²+(2y−N)²]−N². For an interval [a,b], the minimum squared value is zero if it contains zero, else min(a²,b²); the maximum is max(a²,b²). Summing coordinate extrema gives exact bounds. All intermediate integers are below 2^53 for the supported depth, so JS Number and Python integers agree exactly.

## Algorithm and area theorem
Begin with one root and a FIFO queue. Evaluate each visited box. If it is unknown, depth is below d and budget can pay for four children, enqueue those children in fixed order. Otherwise emit the leaf with its reason (certified/depth/budget). Count every evaluated box including parents. Each split replaces one box by four disjoint-interior children with the same union and total area. Induction proves that emitted leaves cover the domain without interior overlap, and evaluation count is 1+4s for s splits. The sum of integer leaf areas w² is N². Consequently, the true reliable-area fraction lies in [R,R+U], and true failure fraction lies in [F,F+U], where R,F,U are the fractions of the respective leaf classes. Increasing budget at fixed depth extends the same breadth-first refinement and cannot increase unknown area. No claim is made that this search is globally optimal.

## Quantitative benchmark (depth 8)

| Model | Budget | Actual evaluations | Reliable % | Failure % | Unknown % |
|---|---:|---:|---:|---:|---:|
| Euler | 65 | 65 | 27.73438 | 48.04688 | 24.21875 |
| Euler | 257 | 257 | 36.40137 | 57.91016 | 5.68848 |
| Euler | 1025 | 1025 | 38.34991 | 60.27374 | 1.37634 |
| Euler | 4097 | 1893 | 38.64899 | 60.63995 | 0.71106 |
| Circle | 65 | 65 | 6.25000 | 57.81250 | 35.93750 |
| Circle | 257 | 257 | 15.13672 | 76.36719 | 8.49609 |
| Circle | 1025 | 1025 | 18.73169 | 79.47388 | 1.79443 |
| Circle | 4097 | 2133 | 19.21997 | 79.99268 | 0.78735 |

Analytic reference area: circle π/16≈0.19634954085. Euler threshold v=(16/(1+8u)−1)/8, clipped at 1 for u≤7/72, gives integral 0.38984010811. Both are inside certified area bounds. Full depth-8 leaf grid contains 65,536 cells; uniform quadtree traversal would evaluate 87,381 boxes, versus 1,893/2,133 here. This is a cost comparison for these analytic bounds, not an accuracy claim about point sampling or wall-clock speed.

## Verification
26 Python tests (including 6 new cases, full JSON parity across 8 inputs, coverage, exact lattice extrema, analytic area bounds, budget monotonicity and invalid inputs); 9 Node tests (3 new); old atlas rebuilt, same-environment verification and JSON Schema passed. Chromium offline exact-source integration checks budget and model changes, shared bilingual selection, box inspection, downloadable JSON, mobile layout and zero page errors. Real HTTP, cross-browser testing and arbitrary-model interval arithmetic remain unverified.

## Deployment and limitations
Stage 03 remote CI succeeded; Deploy atlas failed at actions/configure-pages with Pages site not found. Enable Settings → Pages → Source → GitHub Actions, then rerun the workflow. No external services are required to run the page. The adaptive explorer is a separate page and CLI module, not a new general-purpose plugin registry. Only the two analytic reference models have certified bounds; black-box sampling cannot inherit these guarantees. Fine boxes may be smaller than a display pixel at depth 10; JSON and area statistics remain exact.
