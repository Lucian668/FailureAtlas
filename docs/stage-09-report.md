# Stage 09 — fixed-horizon reliability comparison

## Controlled benchmark

For y' = −λy, y(0)=1, set T=4, λ=i/8, i=1,…,64, N=1,…,64 and h=4/N. The exact endpoint is exp(−i/2). Each method has recurrence y(k+1)=q y(k). With z=−i/(2N), explicit Euler has q=1+z; explicit midpoint q=1+z+z²/2; RK4 q=1+z+z²/2+z³/6+z⁴/24; implicit Euler q=1/(1−z).

Writing d=2N, each q is a rational a/b, b>0. Strict asymptotic stability is equivalent to |a|<b. The integer numerators and denominators fit exactly into JavaScript's safe integer range on this grid. Python's independent Fraction tests check every method and cell. Endpoint error |q^N−exp(−i/2)| is floating-point, not interval-certified. A case is reliable only when both stability and error ≤ ε hold; a stable method may still miss the tolerance.

For methods A and B the 4096 cells partition into both reliable, only A, only B and neither. Fractions refer to this uniform discrete design, not continuous parameter-space area or a population probability. Cost per case is N(s+w t), s the RHS evaluations per step and t the scalar closed-form implicit solves per step. For Euler/midpoint/RK4/implicit Euler respectively (s,t)=(1,0),(2,0),(4,0),(0,1). The chosen positive integer w is an assumption, not measured equivalence. A method is nondominated if no other method has at least as much reliable coverage and at most its mean assumed cost, with one inequality strict. This is not a universal solver ranking or a learned selection policy.

## Default numerical results

At ε=0.01, w=4, explicit Euler and RK4 give 3353 common reliable cells, 0 Euler-only, 331 RK4-only, and 412 neither. Stable/reliable counts respectively: Euler 3600/3353; midpoint 3600/3435; RK4 3754/3684; implicit Euler 4096/3812. Mean cost respectively 32.5, 65, 130, 130. RK4 is dominated by implicit Euler under this specified cost assumption and task. Changing w can alter the nondominated set; it does not alter reliability counts. With λ=4 and N=8, Euler and midpoint are on the strict stability boundary, whereas RK4 and implicit Euler both have |q|=1/3.

## Reproduction and checks

`python -m failureatlas.compare --a euler --b rk4 --tolerance .01 --solve-cost 4` exports the full discrete map and summary. `node --test tests/test_compare.cjs` checks four complete-grid Python/JS parity cases, partitions, cost separation and invalid inputs. Six Python tests include exact rational checks across all grid points, stability boundary, partition reversal, monotonicity, Pareto dominance and invalid inputs. The offline Chromium check uses the actual HTML/CSS/JS, verifies four MathML blocks, selection, keyboard control, bilingual state retention, export against Python and mobile width. It does not verify a hosted deployment or other browsers.

Limits: one linear scalar test equation, fixed uniform steps, finite grid, no measured runtime, no certified endpoint error, no general implicit solver or adaptive control. Further benchmarks should isolate stiffness, transient error, nonlinear systems, and actual computational cost before any general recommendation.
