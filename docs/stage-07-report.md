# Stage 07 — Synthetic population models for ML robustness

## Scope and reproduction

Three new independent experiments, FA-ML-0001–0003, extend the ten prior experiments. The eight original Python registry experiments remain unchanged; the ML experiments are in a separate live research track with independent Python reference computations. These controlled population models isolate mathematical mechanisms, not results of a trained neural network or a real benchmark dataset. No GPU, network service or random seed is needed.

```sh
python -m failureatlas.ml dimension --d 32
python -m failureatlas.ml shift --train .95 --test .1
python -m failureatlas.ml calibration --scale 2 --temp 2
python -m unittest discover -s tests -v
node --test tests/test_ml.cjs
python scripts/ml_browser_smoke.py
```

## 1. Distance concentration and two-prototype 1-NN

One binary signal bit equals the class. Conditional on a query, the same-class and opposite-class prototypes have independent fair noise coordinates. Their Hamming distances are X and 1+Y respectively, where X,Y independently follow Bin(d,1/2). Randomized tie breaking gives accuracy A(d)=P(X≤Y)+0.5P(X=Y+1). Symmetry gives A(d)=0.5+0.5[P(X=Y)+P(X=Y+1)]. Vandermonde's identity yields A(d)=0.5+[C(2d,d)+C(2d,d+1)]/(2·4^d), with the out-of-range coefficient zero at d=0. The binomial point probabilities vanish as d grows; hence A(d) tends to 0.5. Meanwhile the coefficient of variation of noise distance is 1/√d for d>0. This does not imply that every high-dimensional KNN problem fails; feature weights, distributions, prototype counts and metrics matter.

| Noise dimensions | Expected accuracy |
|---:|---:|
| 0 | 100.000% |
| 1 | 87.500% |
| 8 | 68.547% |
| 32 | 59.784% |
| 128 | 54.963% |
| 256 | 53.518% |

Python counts all ordered noise patterns with exact integers and rational normalization; JavaScript sums a binomial recurrence. The browser curve is floating-point evaluation of an analytic probability, not an exact arithmetic certificate. Independent enumeration of all binary noise patterns for d=0…5 verifies the probability formula.

## 2. Shortcut learning and distribution shift

A stable positively oriented binary stump has population accuracy 0.75 in both environments. A shortcut stump has training accuracy q_train and test accuracy q_test. Population 0–1 risk selection over these two fixed hypotheses selects the shortcut precisely when q_train>0.75; ties select the stable signal. For q_train=0.95 and q_test=0.10, the selected rule achieves training/test accuracy 0.95/0.10 while the invariant baseline is 0.75/0.75. The 85-percentage-point gap follows directly from the model. Neither finite-sample training nor discovery of an invariant feature is demonstrated. A real algorithm may also invert or combine features; that is outside this hypothesis class.

## 3. Confidence calibration

Groups have true positive probabilities p=(0.60,0.75,0.90) and weights w=(0.25,0.50,0.25). Model confidence is q=sigmoid((a/T)logit(p)), with a,T>0. All predicted classes are positive, so expected accuracy remains 0.75. At T=a, q=p. Expected Brier score decomposes into p(1−p)+(q−p)^2; expected log loss equals entropy plus KL divergence. Both are minimized at q=p. The reported calibration gap is sum w|p−q| over known groups, not a finite-sample binned ECE estimator.

| Scale a | Temperature T | Accuracy | Group gap | Brier | Log loss |
|---:|---:|---:|---:|---:|---:|
| 2 | 1 | .750 | .120028 | .191558 | .613286 |
| 2 | 2 | .750 | 0 (roundoff) | .176250 | .530691 |
| 2 | 4 | .750 | .107885 | .189218 | .565423 |

The true correction is known by construction; this is not fitted calibration or a claim of improvement on an independent real test set. Real evaluation should separate calibration and held-out data.

## Interface and verification

The new track lives at `website/labs/ml/`, reached from Live Laboratories, preserving the four top-level workspace categories. Shared EN/ZH preference, five additional LaTeX sources compiled into MathML, responsive scientific plots, and language-independent result JSON are provided. The new browser check exercises parameter changes, language state, math layout, JSON export and mobile width. Offline fixture testing does not establish real hosted HTTP or all-browser compatibility. Continuous integration, deployment and weekly verification include the new tests. Future work: finite-sample experiments with frozen seeds and splits; larger CPU benchmarks; support for externally reviewed plugins.

## Knowledge graph integration

Added three experiment nodes, three mathematical mechanism nodes and six curated links, preserving all previous edges. The shared assumption-limitation node is intentionally not a causal bridge. The graph source revision is the remote code commit `c67d219dbc26f8861c235fbe97d04c7aad97d4a9`, which contains the new implementation and all unchanged original evidence source files.

Final review: at a/T=16, direct log(1−q) lost precision (absolute error ≈0.00487 in the expected loss). Both kernels now compute the stable equivalent (1−p)z+log(1+exp(−z)), z=(a/T)logit(p). The graph is pinned to the preceding code commit, whose Brier and population-risk explanations remain valid; this numerical refinement does not change those relationships.
