"""Deterministic reference experiments; only Python's standard library is required."""
from __future__ import annotations
from math import exp, sin, cos, prod, sqrt, isfinite
from dataclasses import dataclass
from typing import Callable

@dataclass(frozen=True)
class Experiment:
    id: str
    domain: str
    title: str
    title_zh: str
    description: str
    description_zh: str
    mechanism: str
    parameter: str
    values: tuple[float, ...]
    default: float
    metric: str
    x_label: str
    y_label: str
    run: Callable[[float], dict]


def outcome(status, metric, explanation, *series):
    if status not in ('reliable', 'boundary', 'failure') or not isfinite(metric):
        raise ValueError('Invalid result')
    return dict(status=status, metric=metric, explanation=explanation,
                series=[dict(name=name, x=list(xs), y=list(ys)) for name, xs, ys in series])


def euler(h):
    n = int(8 / h + 1e-9)
    t = [i*h for i in range(n+1)]
    q = 1-2*h
    y = [q**i for i in range(n+1)]
    exact = [exp(-2*v) for v in t]
    s = 'boundary' if abs(q)==1 else 'reliable' if abs(q)<1 else 'failure'
    return outcome(s, abs(q), f'|1−2h| = {abs(q):.5g}; asymptotic stability requires |1−2h| < 1.', ('Euler', t, y), ('Exact', t, exact))


def gradient(a):
    # f(x)=x²/2, x0=1; x(k+1)=(1-a)x(k)
    k=list(range(21)); q=1-a; y=[q**i for i in k]
    s='boundary' if abs(q)==1 else 'reliable' if abs(q)<1 else 'failure'
    return outcome(s, abs(q), f'Contraction factor |1−η| = {abs(q):.5g}; convergence iff 0 < η < 2.', ('Iterate', k, y), ('Optimum',k,[0]*len(k)))


def central_difference(power):
    # approximation to derivative of sin at x=1, relative scale changes across h
    h=10.0**(-power); exact=cos(1); estimate=(sin(1+h)-sin(1-h))/(2*h)
    err=abs(estimate-exact); threshold=1e-5
    xs=list(range(1,17)); errors=[abs((sin(1+10.0**-p)-sin(1-10.0**-p))/(2*10.0**-p)-exact) for p in xs]
    return outcome('reliable' if err<=threshold else 'failure',err,f'Absolute error {err:.5g}; tolerance {threshold:g}. Very small h amplifies rounding error.',('Error sweep',xs,errors),('Selected h',[power],[err]))


def runge(n_float):
    n=int(n_float); nodes=[-1+2*i/n for i in range(n+1)]; f=lambda x:1/(1+25*x*x)
    ys=[f(x) for x in nodes]
    weights=[1/prod(x-z for j,z in enumerate(nodes) if i!=j) for i,x in enumerate(nodes)]
    def p(x):
        for z,y in zip(nodes,ys):
            if abs(x-z)<1e-14:return y
        terms=[w/(x-z) for w,z in zip(weights,nodes)]
        return sum(t*y for t,y in zip(terms,ys))/sum(terms)
    xs=[-1+2*i/400 for i in range(401)]; truth=[f(x) for x in xs]; pred=[p(x) for x in xs]
    err=max(abs(a-b) for a,b in zip(truth,pred)); threshold=.2
    return outcome('failure' if err>threshold else 'reliable',err,f'Maximum error on a fixed 401-point grid is {err:.5g}; tolerance 0.2. This is a sampled, not certified, supremum.',('Interpolant',xs,pred),('Exact',xs,truth),('Nodes',nodes,ys))


def jacobi(c):
    # A=[[1,c],[c,1]], b=A@[1,1], x0=0. Error follows (-c)^k.
    k=list(range(21)); error=[abs(c)**i for i in k]
    rho=abs(c); s='boundary' if rho==1 else 'reliable' if rho<1 else 'failure'
    return outcome(s,rho,f'Spectral radius |c| = {rho:.5g}; c = 1 also makes A singular, so no unique solution.',('Error norm ∞',k,error),('Zero',k,[0]*len(k)))


def multiple_tests(m_float):
    m=int(m_float); alpha=.05; risk=1-(1-alpha)**m; bonf=1-(1-alpha/m)**m
    xs=list(range(1,m+1)); unadjusted=[1-(1-alpha)**k for k in xs]; adjusted=[1-(1-alpha/k)**k for k in xs]
    return outcome('failure' if risk>alpha+1e-12 else 'reliable',risk,f'Under independent true nulls, P(at least one false positive) = {risk:.2%}; Bonferroni gives {bonf:.2%}.',('Unadjusted',xs,unadjusted),('Bonferroni',xs,adjusted),('Target',xs,[alpha]*len(xs)))


def greedy(amount_float):
    amount=int(amount_float); coins=(4,3,1)
    def g(n):
        count=0
        for c in coins:q,n=divmod(n,c);count+=q
        return count
    dp=[0]+[10**9]*amount
    for n in range(1,amount+1):dp[n]=1+min(dp[n-c] for c in coins if c<=n)
    xs=list(range(amount+1)); gs=[g(n) for n in xs]; gap=gs[-1]-dp[-1]
    return outcome('failure' if gap else 'reliable',gap,f'Coins {{1,3,4}}, amount {amount}: greedy uses {gs[-1]}, optimum {dp[-1]}.',('Greedy',xs,gs),('Dynamic programming',xs,dp))


def simpson(mix):
    # A succeeds at 90% / 30%; B at 80% / 20%. A high group share=mix, B=1-mix.
    a=.9*mix+.3*(1-mix); b=.8*(1-mix)+.2*mix; diff=a-b
    s='boundary' if abs(diff)<1e-12 else 'failure' if diff<0 else 'reliable'
    return outcome(s,diff,f'Group-level differences are +0.1 in both groups; aggregate A−B = {diff:.5g}. A negative value reverses the direction.',('A',[0,1,2],[.9,.3,a]),('B',[0,1,2],[.8,.2,b]))


def seq(start,stop,step):return tuple(round(start+i*step,10) for i in range(round((stop-start)/step)+1))

EXPERIMENTS = (
 Experiment('FA-NUM-0001','Numerical analysis','Explicit Euler stability','显式欧拉法稳定性','A stable differential equation can produce unstable numerical trajectories.','稳定的微分方程可能产生发散的数值轨迹。','Exact amplification factor: q = 1 − 2h. The labels describe asymptotic stability, not accuracy.','Step size h',seq(.1,1.8,.1),.4,'Amplification |q|','Time t','y(t)',euler),
 Experiment('FA-OPT-0001','Optimization','Gradient descent stability','梯度下降的学习率边界','A convex quadratic still diverges for a poorly chosen learning rate.','即使目标函数严格凸，学习率不当也会导致发散。','For f(x)=x²/2, xₖ₊₁=(1−η)xₖ.','Learning rate η',seq(.1,2.6,.1),1.4,'Contraction factor','Iteration k','xₖ',gradient),
 Experiment('FA-NUM-0002','Numerical analysis','Finite-difference cancellation','中心差分与舍入误差','Smaller steps eventually make a derivative approximation worse.','步长过小时，舍入误差会破坏数值微分精度。','Central differences have O(h²) truncation error and rounding effects of roughly O(ε/h).','Exponent p (h=10⁻ᵖ)',tuple(range(1,17)),8,'Absolute derivative error','Exponent p','Absolute error',central_difference),
 Experiment('FA-NUM-0003','Numerical analysis','Runge phenomenon','Runge 插值现象','Increasing polynomial degree on equispaced nodes can amplify endpoint error.','等距节点的高次插值可能放大区间端部误差。','Runge function 1/(1+25x²); barycentric interpolation on equispaced nodes.','Polynomial degree',tuple(range(2,21,2)),10,'Sampled maximum error','x','f(x)',runge),
 Experiment('FA-NUM-0004','Numerical analysis','Jacobi spectral boundary','Jacobi 迭代的谱半径边界','Off-diagonal coupling determines convergence of a symmetric two-variable iteration.','非对角耦合强度决定二元 Jacobi 迭代是否收敛。','Iteration matrix [[0,−c],[−c,0]]; spectral radius |c|. At c=1 the system is singular.','Coupling c',seq(0,1.5,.1),.8,'Spectral radius','Iteration k','Infinity norm error',jacobi),
 Experiment('FA-STAT-0001','Statistics','Multiple testing','多重检验与假阳性','Independent tests at nominal 5% can jointly exceed a 5% false-positive risk.','多个独立的显著性检验会累积第一类错误。','Independent true nulls; family-wise error 1−(1−α)^m.','Number of tests m',tuple(range(1,51)),20,'Family-wise error','Test count','Probability',multiple_tests),
 Experiment('FA-OPT-0002','Optimization','Greedy coin counterexample','贪心找零的反例','Largest-first coin selection is not always optimal.','每次选择最大面额的贪心策略不一定最优。','Coin system {1,3,4}; dynamic programming provides an exact comparison.','Amount',tuple(range(1,31)),6,'Excess coins','Amount','Coins used',greedy),
 Experiment('FA-STAT-0002','Statistics','Simpson reversal','Simpson 悖论','A direction that holds in each stratum can reverse after aggregation.','每个分组中成立的比较关系可能在整体上反转。','A has +0.1 success advantage in both strata; mixing weights differ by group.','A high-stratum proportion',seq(0,1,.05),.2,'Aggregate A−B','Stratum (0=high, 1=low, 2=all)','Success probability',simpson),
)
REGISTRY = {e.id:e for e in EXPERIMENTS}


def run_experiment(experiment_id: str, value: float) -> dict:
    if experiment_id not in REGISTRY: raise ValueError(f'Unknown experiment: {experiment_id}')
    e=REGISTRY[experiment_id]
    if not isfinite(value) or value not in e.values: raise ValueError(f'Parameter must be one of {e.values}')
    return {'id':e.id,'parameter':value,**e.run(value)}


def phase_map():
    """Exact 2D Euler boundary for y'=-lambda*y, lambda>0 and h>0."""
    hs=seq(.1,2,.1); lambdas=seq(.2,4,.2)
    cells=[]
    for lam in lambdas:
        row=[]
        for h in hs:
            q=abs(1-lam*h)
            row.append('boundary' if abs(q-1)<1e-12 else 'reliable' if q<1 else 'failure')
        cells.append(row)
    return {'x':hs,'y':lambdas,'cells':cells,'condition':'0 < λh < 2','title':'Euler stability phase map'}
