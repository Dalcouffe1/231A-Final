"""Midterm Mastery content: step-by-step solutions and verified variations.

SOLUTION_STEPS follow the posted solutions in Midterm/ME_C231A_Midterm_F26.pdf
(pages noted per question). The "why" text is an authored study explanation,
not professor-written material. Variation generators are deterministic for a
given variant number; test_mastery.py re-derives every answer independently.
Inline math uses $...$ and is rendered with KaTeX in the browser.
"""
import random
from fractions import Fraction
from math import exp, sqrt


def step(title, work, why):
    return {"title": title, "work": work, "why": why}


SOLUTION_STEPS = {
    1: [
        step("Write the Euler model",
             r"$x_{k+1}=(I+T_sA^c)x_k$, so $A=\begin{bmatrix}1-0.1T_s&0\\4T_s&1-0.5T_s\end{bmatrix}$.",
             r"Forward Euler replaces $\dot x(kT_s)$ by $(x_{k+1}-x_k)/T_s$. Solving for $x_{k+1}$ gives $I+T_sA^c$."),
        step("Read off the eigenvalues",
             r"$\lambda_1=1-0.1T_s,\ \lambda_2=1-0.5T_s$.",
             r"$A$ is lower triangular, so $\det(\lambda I-A)$ is the product of the diagonal terms. The off-diagonal 4 does not affect stability."),
        step("Apply the discrete-time test",
             r"$|1-0.1T_s|<1\iff 0<T_s<20$ and $|1-0.5T_s|<1\iff 0<T_s<4$.",
             r"A discrete LTI system is asymptotically stable iff every eigenvalue is strictly inside the unit disk. $|1-aT_s|<1 \iff 0<aT_s<2$."),
        step("Intersect the intervals",
             r"$T_s\in(0,4)$.",
             r"Both modes must be stable, so the fastest continuous mode ($|\lambda|=0.5$) sets the limit $T_s<2/0.5$. A stable continuous system can have an unstable Euler model if $T_s$ is too large."),
    ],
    2: [
        step("Continuous-time condition",
             r"$f(\bar x)=0$: $\bar x_2-\bar x_1=0$ and $\bar x_1^2-\bar x_2=0$.",
             r"An equilibrium of $\dot x=f(x)$ has zero velocity, so the vector field itself must vanish."),
        step("Solve (a)",
             r"$\bar x_2=\bar x_1\Rightarrow \bar x_1^2-\bar x_1=\bar x_1(\bar x_1-1)=0$, so $\bar x\in\{(0,0),(1,1)\}$.",
             r"Eliminate one variable with the linear equation, then factor the polynomial. Every root gives an equilibrium."),
        step("Discrete-time condition",
             r"$f(\bar x)=\bar x$: $\bar x_2-\bar x_1=\bar x_1$ and $\bar x_1^2-\bar x_2=\bar x_2$, i.e. $\bar x_2=2\bar x_1,\ \bar x_1^2=2\bar x_2$.",
             r"A fixed point of $x[k+1]=f(x[k])$ maps to itself. Setting $f=0$ here is the classic mistake."),
        step("Solve (b)",
             r"$\bar x_1^2-4\bar x_1=\bar x_1(\bar x_1-4)=0$, so $\bar x\in\{(0,0),(4,8)\}$.",
             r"The same function $f$ gives different equilibria in the two settings because the defining equations differ."),
    ],
    3: [
        step("What the ZOH model computes",
             r"$x_{k+1}=e^{AT_s}x_k+\left(\int_0^{T_s}e^{A\tau}d\tau\right)Bu_k$.",
             r"Variation of constants with $u$ held constant on $[kT_s,(k+1)T_s)$ integrates the linear ODE exactly over each interval."),
        step("What the Euler model computes",
             r"$x_{k+1}=(I+T_sA)x_k+T_sBu_k$.",
             r"$I+T_sA$ is the first-order Taylor truncation of $e^{AT_s}$, so each step makes an $O(T_s^2)$ error that accumulates."),
        step("Match the figures",
             r"A $\to$ ZOH (samples lie on the continuous curve); B $\to$ Euler (samples drift off it).",
             r"The input in Figure 1 only changes at multiples of $T_s$, exactly the ZOH assumption, so ZOH is exact at every sample instant."),
    ],
    4: [
        step("Draw the geometry",
             r"Feasible set $\{\|x\|_\infty\le1\}$ is the square $[-1,1]^2$. Level sets $\|x-(1,2)\|_1=c$ are diamonds centred at $(1,2)$.",
             r"Growing $c$ from 0, the optimum is the first point where a diamond touches the square."),
        step("Identify and certify the optimizer",
             r"$x^\star=(1,1)$ with value 1. For any feasible $x$: $|x_1-1|+|x_2-2|\ge 0+(2-x_2)\ge1$.",
             r"The lower bound uses $x_2\le1$, and it is attained at $x=(1,1)$, so this is a global optimum (the question only asks for the graphical answer)."),
        step("Epigraph variables for the objective",
             r"$\min\ t_1+t_2$ s.t. $-t_1\le x_1-1\le t_1,\ -t_2\le x_2-2\le t_2$.",
             r"$|a|\le t\iff -t\le a\le t$. Because $t_i$ has a positive cost coefficient, at the optimum $t_i=|x_i-c_i|$, so the LP has the same optimizer."),
        step("Linear constraints for the feasible set",
             r"$-1\le x_1\le1,\ -1\le x_2\le1$ (or $t_3\le1,\ -t_3\le x_i\le t_3$).",
             r"$\max_i|x_i|\le1$ is equivalent to bounding every coordinate, which is already affine. Both versions received full credit."),
    ],
    5: [
        step("Choose decision variables",
             r"$z_i\in\{0,1\}$, $z_i=1$ iff the warehouse is built at $p_i$; $\sum_{i=1}^K z_i=1$.",
             r"Site choice is a discrete decision. A one-hot vector selects exactly one site."),
        step("Objective",
             r"$\min\ \sum_{i=1}^K\sum_{j=1}^L z_i\|p_i-q_j\|_2^2$.",
             r"All locations are known, so each distance is a constant $d_{ij}$; the objective is linear in $z$."),
        step("Distance cap",
             r"$z_i\|p_i-q_j\|_2\le D_{\max}$ for all $i,j$.",
             r"If $z_i=0$ the constraint is $0\le D_{\max}$ (inactive). If $z_i=1$ it enforces the cap for every customer of the chosen site."),
        step("Convexity",
             r"Not convex.",
             r"The feasible set is a subset of $\{0,1\}^K$: e.g. the midpoint of two feasible one-hot vectors is not binary, so the feasible set is not convex."),
    ],
    6: [
        step("Hessians",
             r"$\nabla^2(x_1^2+\theta x_2)=\nabla^2(x_1^2-x_2)=\begin{bmatrix}2&0\\0&0\end{bmatrix}\succeq0$.",
             r"A twice-differentiable function is convex iff its Hessian is PSD everywhere. The linear term $\theta x_2$ has zero Hessian, so this holds for every $\theta$."),
        step("Conclude convexity",
             r"Convex objective, convex $g(x)\le0$, no equality constraints $\Rightarrow$ convex program.",
             r"A sublevel set of a convex function is convex, so the feasible set $\{x_2\ge x_1^2\}$ is convex."),
        step("Lagrangian",
             r"$L(x,u)=x_1^2+\theta x_2+u(x_1^2-x_2)$, $u\ge0$.",
             r"One multiplier per inequality constraint."),
        step("KKT conditions",
             r"$x_1^{\star2}-x_2^\star\le0,\ u^\star\ge0,\ u^\star(x_1^{\star2}-x_2^\star)=0,\ \begin{bmatrix}2x_1^\star(1+u^\star)\\ \theta-u^\star\end{bmatrix}=0$.",
             r"Primal feasibility, dual feasibility, complementary slackness, stationarity $\nabla_xL=0$."),
        step("Beyond the question: solve them",
             r"$u^\star=\theta$. For $\theta>0$: $x^\star=(0,0)$. For $\theta<0$ no KKT point exists and the problem is unbounded ($x_2\to\infty$).",
             r"Stationarity in $x_2$ forces $u=\theta$, which needs $\theta\ge0$. This extension is an authored check, not part of the posted answer."),
    ],
    7: [
        step("(a) Compare feasible sets",
             r"$\{g_i\le0\}\subseteq\{g_i\le\epsilon\}\Rightarrow p_\epsilon^\star\le p^\star$.",
             r"Minimizing over a larger set can only keep or lower the optimal value."),
        step("(b) Read the multipliers",
             r"$u_1^\star=4>0\Rightarrow g_1(x^\star)=0$ (active); $u_2^\star=0$.",
             r"Complementary slackness $u_i^\star g_i(x^\star)=0$. A positive multiplier means the constraint is blocking descent directions."),
        step("Relaxing $g_2$ does nothing",
             r"$(x^\star,u^\star,v^\star)$ still satisfies the relaxed KKT conditions, so $x^\star$ stays optimal.",
             r"$g_2(x^\star)\le0\le\epsilon$, stationarity is unchanged and $u_2^\star=0$ keeps complementary slackness. With convexity, KKT is sufficient."),
        step("Relax $g_1$",
             r"Relax $g_1$; locally $p^\star(\epsilon)\approx p^\star-u_1^\star\epsilon=p^\star-4\epsilon$.",
             r"The multiplier is the sensitivity of the optimal value to the constraint level (when the value function is differentiable)."),
    ],
    8: [
        step("Same $Q$, different $R$: (i) vs (ii)",
             r"(i) has $R=0.2$, (ii) has $R=1$. Smaller $R$ makes inputs cheaper.",
             r"Cheaper input gives a larger peak $|u_k|$ and faster convergence: B has $u\approx-65$, C has $u\approx-40$. So (i)$\to$B, (ii)$\to$C."),
        step("(iii) weights velocity heavily",
             r"$Q=\mathrm{diag}(10,100)$ penalizes $v_k$ ten times more than $p_k$.",
             r"The controller keeps $|v_k|$ small (about $-1.5$) and the position decays slowly: plot A."),
        step("Magnitude limit",
             r"$|u_k|\le u_{\max},\ k=0,\dots,T-1$.",
             r"One constraint per decision variable. Each absolute value is two linear inequalities."),
        step("Rate limit",
             r"$|u_{k+1}-u_k|\le\Delta u_{\max},\ k=0,\dots,T-2$ (or $|u_k-u_{k-1}|\le\Delta u_{\max},\ k=0,\dots,T-1$ with known $u_{-1}$).",
             r"A rate limit constrains differences of consecutive inputs; check the index range so you neither miss nor invent a pair."),
    ],
    9: [
        step("(a) Different problems",
             r"In general $u_0^{\star,N}\ne u_0^{\star,2N}$.",
             r"The terminal cost acts at a different time and the cost-to-go differs: the Riccati recursion runs $N$ vs $2N$ steps, so $P_1$ and the first gain differ."),
        step("A concrete counterexample",
             r"$x^+=x+u,\ Q=R=P=1$: $N=1$ gives $u_0=-x_0/2$; $N=2$ gives $u_0=-3x_0/5$.",
             r"Authored check. $N=1$: minimize $u^2+(x_0+u)^2$. $N=2$ is exactly Question 10's problem."),
        step("(b) Feasibility of the truncated sequence",
             r"$(u_0^{\star,2N},\dots,u_{N-1}^{\star,2N})$ is feasible for the $N$-step problem.",
             r"The only constraints are the dynamics from the same $x(0)$, which any input sequence satisfies."),
        step("(b) Optimality",
             r"$J_N(u^{\star,N})\le J_N(u^{\star,2N}_{0:N-1})$.",
             r"$u^{\star,N}$ minimizes $J_N$ over all feasible sequences, including the truncated one."),
    ],
    10: [
        step("First step with the disturbance",
             r"$u_0=-\tfrac35\cdot5=-3$, $\hat x_1=5-3+2=4$.",
             r"The plan predicted $x_1=2$, but the measured state includes $w_0=2$."),
        step("Option 1: keep the plan",
             r"$u_1=-\tfrac15x_0=-1$, $\hat x_2=3$, $J=25+9+16+1+9=60$.",
             r"The precomputed input ignores the measurement, so the disturbance is not corrected."),
        step("Option 2: re-optimize",
             r"$\min_{u_1}\ \hat x_1^2+u_1^2+(\hat x_1+u_1)^2\Rightarrow 2u_1+2(\hat x_1+u_1)=0\Rightarrow u_1=-\hat x_1/2=-2$, $\hat x_2=2$.",
             r"Substitute the dynamics, then set the derivative to zero; the cost is strictly convex in $u_1$."),
        step("Compare",
             r"$J=25+9+16+4+4=58<60$. Option 1 is open loop, Option 2 is closed loop (feedback).",
             r"Only option 2 uses the measured $\hat x_1$. With no disturbance both coincide, which is why the plan was optimal nominally."),
    ],
}


VARIATION_TEMPLATES = [
    {"id": f"mq{n}", "question": n, "topic": topic, "title": f"Midterm Q{n} variation · {title}",
     "difficulty": "Exam core", "type": kind, "origin": "variation"}
    for n, topic, title, kind in [
        (1, "euler", "Euler stability", "number"),
        (2, "equilibria", "Equilibria", "matrix"),
        (3, "zoh", "Exact ZOH sample", "number"),
        (4, "norms", "Norm optimization", "matrix"),
        (5, "integer", "Site selection", "choice"),
        (6, "kkt", "KKT solution", "number"),
        (7, "duality", "Sensitivity", "number"),
        (8, "cftoc", "CFTOC constraints and tuning", "choice"),
        (9, "lqr", "Horizon dependence", "matrix"),
        (10, "feedback", "Open vs closed loop", "matrix"),
    ]
]


def num(value):
    value = Fraction(value)
    return str(value.numerator) if value.denominator == 1 else f"{value.numerator}/{value.denominator}"


def tex(value):
    value = Fraction(value)
    if value.denominator == 1:
        return str(value.numerator)
    sign = "-" if value < 0 else ""
    return rf"{sign}\tfrac{{{abs(value.numerator)}}}{{{value.denominator}}}"


def v1(rng):
    rates = [Fraction(1, 10), Fraction(1, 5), Fraction(1, 4), Fraction(2, 5), Fraction(1, 2), Fraction(4, 5),
             Fraction(1), Fraction(2), Fraction(5, 2), Fraction(4)]
    a, b = rng.sample(rates, 2)
    c = rng.choice([1, 2, 3, 4, -2])
    lower = rng.random() < 0.5
    A = [[-a, 0], [c, -b]] if lower else [[-a, c], [0, -b]]
    cutoff = 2 / max(a, b)
    shape = "lower" if lower else "upper"
    prompt = (rf"For $\dot x=A^cx$ with $A^c=\begin{{bmatrix}}{tex(A[0][0])}&{tex(A[0][1])}\\{tex(A[1][0])}&{tex(A[1][1])}\end{{bmatrix}}$, "
              rf"the Euler discretization is asymptotically stable for $0<T_s<T_{{\max}}$. Give $T_{{\max}}$.")
    steps = [step("Euler matrix", rf"$A=I+T_sA^c$ is {shape} triangular with diagonal $1-{tex(a)}T_s,\ 1-{tex(b)}T_s$.",
                  "Triangular matrices have their eigenvalues on the diagonal."),
             step("Unit-disk test", rf"$|1-aT_s|<1\iff0<T_s<2/a$: bounds ${tex(2 / a)}$ and ${tex(2 / b)}$.",
                  "Each eigenvalue must lie strictly inside the unit disk."),
             step("Intersect", rf"$T_{{\max}}={tex(cutoff)}$.", "The fastest mode sets the bound.")]
    return dict(prompt=prompt, expected=float(cutoff), tolerance=1e-4,
                data={"A": [[float(x) for x in row] for row in A]}, steps=steps,
                explanation=f"T_max = 2/max decay rate = {num(cutoff)}.")


def v2(rng):
    a, b = rng.randint(1, 3), rng.randint(1, 3)
    kind = rng.choice(["continuous", "discrete"])
    f = rf"f(z)=\begin{{bmatrix}}z_2-{a if a > 1 else ''}z_1\\ z_1^2-{b if b > 1 else ''}z_2\end{{bmatrix}}"
    if kind == "continuous":
        point = [a * b, a * a * b]
        system, cond = r"$\dot x=f(x)$", r"$f(\bar x)=0$"
        work = rf"$\bar x_2={a}\bar x_1,\ \bar x_1^2={b}\bar x_2={a * b}\bar x_1$"
    else:
        point = [(1 + a) * (1 + b), (1 + a) ** 2 * (1 + b)]
        system, cond = r"$x[k+1]=f(x[k])$", r"$f(\bar x)=\bar x$"
        work = rf"$\bar x_2={1 + a}\bar x_1,\ \bar x_1^2={1 + b}\bar x_2={(1 + a) * (1 + b)}\bar x_1$"
    prompt = (rf"Let ${f}$. Find all equilibria of {system}. Enter them as a JSON list of points, e.g. [[0,0],[p,q]].")
    steps = [step("Equilibrium condition", cond, "Continuous: zero velocity. Discrete: the map returns the same state."),
             step("Eliminate and factor", work, "Use the linear equation to eliminate $z_2$, then factor out $\\bar x_1$."),
             step("Points", rf"$(0,0)$ and $({point[0]},{point[1]})$.", "Each root of the factored polynomial gives one point.")]
    return dict(prompt=prompt, expected=[[0, 0], point], unordered=True, data={"a": a, "b": b, "kind": kind},
                steps=steps, explanation=f"Equilibria: (0,0) and ({point[0]},{point[1]}).")


def v3(rng):
    a = rng.choice([0.5, 1, 2, 3])
    h = rng.choice([0.1, 0.25, 0.5, 1])
    x0 = rng.choice([-2, -1, 1, 2, 3])
    u = rng.choice([-1, 1, 2])
    ad = exp(-a * h)
    exact = ad * x0 + (1 - ad) / a * u
    euler = (1 - a * h) * x0 + h * u
    prompt = (rf"For $\dot x=-{a}x+u$ with $x(0)={x0}$ and the input held at $u={u}$ on $[0,{h}]$, compute $x_1$ from the "
              rf"zero-order-hold discretization with $T_s={h}$ (4 significant digits). Compare it with forward Euler.")
    steps = [step("ZOH matrices", rf"$A_d=e^{{-{a}\cdot{h}}}={ad:.6f},\ B_d=\frac{{1-e^{{-{a}\cdot{h}}}}}{{{a}}}={(1 - ad) / a:.6f}$.",
                  r"$B_d=\int_0^{T_s}e^{A\tau}d\tau\,B$ for a scalar $A=-a$."),
             step("ZOH sample", rf"$x_1=A_dx_0+B_du={exact:.6f}$, exactly $x(T_s)$.", "Exact because $u$ is constant on the interval."),
             step("Euler for comparison", rf"$x_1^{{E}}=(1-{a}\cdot{h}){x0}+{h}\cdot{u}={euler:.6f}$.",
                  "Euler uses the slope at the start of the interval; its error grows with $T_s$.")]
    return dict(prompt=prompt, expected=exact, tolerance=5e-4, data={"a": a, "x0": x0, "u": u, "h": h}, steps=steps,
                explanation=f"ZOH x1 = {exact:.6f}; Euler gives {euler:.6f}.")


def v4(rng):
    r = rng.choice([1, 2])
    choices = [v for v in range(-5, 6) if abs(v) != r]
    c = [rng.choice(choices), rng.choice(choices)]
    objective = rng.choice(["1", "1", "inf"])
    clip = [max(-r, min(r, ci)) for ci in c]
    excess = [max(abs(ci) - r, 0) for ci in c]
    if objective == "1":
        ask = rng.choice(["optimizer", "value"])
        value = sum(excess)
    else:
        ask, value = "value", max(excess)
    norm = r"\|x-c\|_1" if objective == "1" else r"\|x-c\|_\infty"
    target = "the optimizer as [x1,x2]" if ask == "optimizer" else "the optimal value"
    prompt = rf"Minimize ${norm}$ subject to $\|x\|_\infty\le{r}$ with $c=({c[0]},{c[1]})$. Give {target}."
    steps = [step("Separate the problem", rf"The box constraint is $|x_i|\le{r}$ per coordinate.",
                  "Box constraints decouple the coordinates."),
             step("Project", rf"Nearest box point: $x^\star=({clip[0]},{clip[1]})$; per-coordinate gaps $({excess[0]},{excess[1]})$.",
                  "Each $|x_i-c_i|$ is minimized by clipping $c_i$ to $[-r,r]$."),
             step("Value", rf"{'Sum' if objective == '1' else 'Max'} of the gaps $={value}$.",
                  r"$\ell_1$ adds the coordinate errors, $\ell_\infty$ takes the largest."),
             step("LP form", r"$\min\sum t_i$ (or $\min t$) s.t. $-t_i\le x_i-c_i\le t_i$, $-r\le x_i\le r$.",
                  "Epigraph variables turn the norm into affine constraints.")]
    return dict(prompt=prompt, expected=clip if ask == "optimizer" else value, steps=steps,
                type="matrix" if ask == "optimizer" else "number",
                data={"c": c, "r": r, "objective": objective, "ask": ask},
                explanation=f"x* = ({clip[0]},{clip[1]}), optimal value {value}.")


def v5(rng):
    while True:
        sites = [[rng.randint(0, 8), rng.randint(0, 8)] for _ in range(3)]
        customers = [[rng.randint(0, 8), rng.randint(0, 8)] for _ in range(4)]
        if len({tuple(s) for s in sites}) < 3:
            continue
        reach = [max(sqrt((s[0] - q[0]) ** 2 + (s[1] - q[1]) ** 2) for q in customers) for s in sites]
        cost = [sum((s[0] - q[0]) ** 2 + (s[1] - q[1]) ** 2 for q in customers) for s in sites]
        dmax = rng.choice(sorted(set(round(x + 0.5) for x in reach)))
        feasible = [i for i in range(3) if reach[i] <= dmax]
        if not feasible:
            continue
        best = min(feasible, key=lambda i: cost[i])
        if sum(cost[i] == cost[best] for i in feasible) == 1 and min(abs(r - dmax) for r in reach) > 1e-6:
            break
    def fmt(points):
        return ", ".join(f"({x},{y})" for x, y in points)
    prompt = (rf"Sites $p_1,p_2,p_3$ = {fmt(sites)}; customers {fmt(customers)}; $D_{{\max}}={dmax}$. "
              r"Using the midterm formulation (minimize the sum of squared distances, cap every distance), which site is optimal?")
    table = r"\quad ".join(rf"p_{i + 1}:\ \textstyle\sum d^2={cost[i]},\ \max d={reach[i]:.2f}" for i in range(3))
    steps = [step("Precompute data", rf"${table}$", "Distances are constants, so the objective is linear in the binary $z_i$."),
             step("Apply the cap", rf"Feasible sites: {', '.join(f'$p_{i + 1}$' for i in feasible)}.",
                  r"$z_i\|p_i-q_j\|\le D_{\max}$ rules out any site with a customer farther than $D_{\max}$."),
             step("Choose", rf"$p_{best + 1}$ has the smallest cost among feasible sites.",
                  "With $\\sum z_i=1$ the MILP reduces to comparing feasible sites.")]
    return dict(prompt=prompt, choices=["Site p1", "Site p2", "Site p3"], expected=str(best),
                data={"sites": sites, "customers": customers, "dmax": dmax}, steps=steps,
                explanation=f"Optimal site: p{best + 1}.")


def v6(rng):
    theta = rng.randint(1, 4)
    a = rng.choice([-6, -4, -3, 2, 3, 5, 6])
    ask = rng.choice(["multiplier", "x1"])
    x1 = Fraction(a, 1 + theta)
    shift = f"x_1-{a}" if a > 0 else f"x_1+{-a}"
    prompt = (rf"Minimize $({shift})^2+{theta}x_2$ subject to $x_1^2-x_2\le0$. "
              + ("Give the optimal multiplier $u^\\star$." if ask == "multiplier" else "Give $x_1^\\star$."))
    steps = [step("Convexity", r"Hessians $\mathrm{diag}(2,0)\succeq0$; Slater holds at $(0,1)$.",
                  "Convex with a strictly feasible point, so KKT is necessary and sufficient."),
             step("Stationarity", rf"$2({shift})+2ux_1=0,\ {theta}-u=0\Rightarrow u^\star={theta}$.",
                  r"Differentiate $L=(x_1-a)^2+\theta x_2+u(x_1^2-x_2)$."),
             step("Complementary slackness", r"$u^\star>0\Rightarrow x_2^\star=x_1^{\star2}$.", "The constraint is active."),
             step("Solve", rf"$x_1^\star=\frac{{{a}}}{{1+{theta}}}={tex(x1)}$, $x_2^\star={tex(x1 * x1)}$.",
                  "Substitute $u^\\star$ into the $x_1$ stationarity equation.")]
    return dict(prompt=prompt, expected=float(theta if ask == "multiplier" else x1), tolerance=1e-4,
                data={"a": a, "theta": theta, "ask": ask}, steps=steps,
                explanation=f"u* = {theta}, x1* = {num(x1)}, x2* = {num(x1 * x1)}.")


def v7(rng):
    a = rng.randint(1, 5)
    b = a + rng.randint(1, 4)
    eps = rng.choice([Fraction(1, 10), Fraction(1, 4), Fraction(1, 2)])
    ask = rng.choice(["multiplier", "relaxed-value", "which"])
    base = rf"Consider $\min x^2$ s.t. $g_1(x)={a}-x\le0$, $g_2(x)=x-{b}\le0$."
    steps = [step("Solve", rf"$x^\star={a}$, $p^\star={a * a}$; $g_1$ active, $g_2$ inactive.",
                  "The unconstrained minimizer 0 violates $x\\ge a$, so the bound is active."),
             step("Multipliers", rf"$2x-u_1+u_2=0$ with $u_2=0\Rightarrow u_1^\star={2 * a}$.",
                  r"Complementary slackness forces $u_2=0$ because $g_2(x^\star)<0$."),
             step("Relax $g_1$", rf"$x\ge{a}-\epsilon$ gives $p^\star_\epsilon=({a}-\epsilon)^2\approx p^\star-{2 * a}\epsilon$.",
                  "The multiplier is the local sensitivity of the optimal value."),
             step("Relax $g_2$", r"Optimum unchanged.", "A zero multiplier means the constraint is not limiting the value.")]
    if ask == "multiplier":
        return dict(prompt=base + r" Give $u_1^\star$.", expected=2 * a, data=locals_subset(a, b, eps, ask), steps=steps,
                    explanation=f"u1* = {2 * a}.")
    if ask == "relaxed-value":
        value = (a - eps) ** 2
        return dict(prompt=base + rf" Relax $g_1$ to $g_1\le{tex(eps)}$. Give the new optimal value.", expected=float(value),
                    tolerance=1e-6, data=locals_subset(a, b, float(eps), ask), steps=steps, explanation=f"p*_eps = {num(value)}.")
    return dict(prompt=base + r" A solver reports $u_1^\star=" + str(2 * a) + r",\ u_2^\star=0$. Which constraint should you relax to lower the optimal value?",
                type="choice", choices=["Relax g1", "Relax g2", "Either one works equally", "Neither can change it"], expected="0",
                data=locals_subset(a, b, float(eps), ask), steps=steps, explanation="Relax g1: its multiplier is positive.")


def locals_subset(a, b, eps, ask):
    return {"a": a, "b": b, "eps": float(eps), "ask": ask}


CFTOC_CHOICES = [
    ("With $Q$ fixed, $R$ is increased from $0.2$ to $1$ in the cart CFTOC. What changes?",
     ["Smaller peak input and slower convergence", "Larger peak input and faster convergence",
      "No change because the terminal constraint fixes the trajectory", "The problem becomes infeasible"], "0",
     "A larger R makes input more expensive, so the optimizer uses less input and converges more slowly."),
    ("The weights change from $Q=\\mathrm{diag}(100,10)$ to $Q=\\mathrm{diag}(10,100)$ with $R=1$. What do you expect?",
     ["Smaller velocities and slower position convergence", "Larger velocities and faster convergence",
      "Identical trajectories", "Velocity overshoot past zero"], "0",
     "Penalizing velocity much more than position keeps |v| small, so the cart creeps toward the origin."),
    ("With inputs $u_0,\\dots,u_{T-1}$ and no known $u_{-1}$, which constraint set enforces a rate limit $\\Delta u_{\\max}$?",
     ["$|u_{k+1}-u_k|\\le\\Delta u_{\\max},\\ k=0,\\dots,T-2$", "$|u_{k+1}-u_k|\\le\\Delta u_{\\max},\\ k=0,\\dots,T-1$",
      "$|u_k|\\le\\Delta u_{\\max},\\ k=0,\\dots,T-1$", "$\\sum_k|u_k|\\le\\Delta u_{\\max}$"], "0",
     "There are T−1 consecutive pairs; k = T−1 would reference the nonexistent u_T."),
    ("The horizon of the cart CFTOC (terminal constraint $x_T=0$, $|u_k|\\le u_{\\max}$) is cut from 50 to 2. What can happen?",
     ["The problem can become infeasible", "The optimal cost must decrease", "The optimal inputs are unchanged",
      "The terminal constraint becomes redundant"], "0",
     "With bounded acceleration the cart may be unable to reach the origin in two steps, so no feasible input exists."),
]


def v8(rng):
    if rng.random() < 0.4:
        T = rng.choice([10, 20, 30, 50, 80])
        count = 4 * T - 2
        prompt = (rf"For a CFTOC with inputs $u_0,\dots,u_{{{T - 1}}}$, write $|u_k|\le u_{{\max}}$ and "
                  r"$|u_{k+1}-u_k|\le\Delta u_{\max}$ as scalar linear inequalities. How many inequalities are there?")
        steps = [step("Magnitude", rf"{T} inputs $\times$ 2 inequalities $={2 * T}$.", r"$|a|\le b\iff -b\le a\le b$."),
                 step("Rate", rf"{T - 1} consecutive pairs $\times$ 2 $={2 * (T - 1)}$.", r"Pairs $k=0,\dots,T-2$."),
                 step("Total", rf"${count}$.", "")]
        return dict(prompt=prompt, type="number", expected=count, data={"ask": "count", "T": T}, steps=steps,
                    explanation=f"2T + 2(T−1) = {count}.")
    prompt, choices, expected, why = CFTOC_CHOICES[rng.randrange(len(CFTOC_CHOICES))]
    steps = [step("Reasoning", "See the explanation below.", why), step("Exam link", "Midterm Question 8 parts (a) and (b).",
                                                                      "Re-read the official matching and constraint answers.")]
    return dict(prompt=prompt, type="choice", choices=choices, expected=expected, data={"ask": "choice"}, steps=steps,
                explanation=why)


def riccati_first_input(q, r, p, x0, N):
    P = Fraction(p)
    for _ in range(N - 1):
        P = q + P - P * P / (r + P)
    return -P / (r + P) * x0


def v9(rng):
    q, r, p = rng.randint(1, 3), rng.randint(1, 3), rng.randint(1, 3)
    x0 = rng.choice([-10, -6, 4, 5, 6, 10])
    u1, u2 = riccati_first_input(q, r, p, x0, 1), riccati_first_input(q, r, p, x0, 2)
    P1 = q + Fraction(p) - Fraction(p * p, r + p)
    c = lambda k: "" if k == 1 else str(k)
    prompt = (rf"For $x_{{k+1}}=x_k+u_k$ with stage cost ${c(q)}x_k^2+{c(r)}u_k^2$ and terminal cost ${c(p)}x_N^2$, $x_0={x0}$: "
              r"give the optimal first input for horizon $N=1$ and for $N=2$ as [u0 for N=1, u0 for N=2].")
    steps = [step("N = 1", rf"$u_0=-\frac{{P}}{{R+P}}x_0=-\frac{{{p}}}{{{r}+{p}}}\cdot{x0}={tex(u1)}$.",
                  r"Minimize $Ru^2+P(x_0+u)^2$."),
             step("Riccati step", rf"$P_1=Q+P-\frac{{P^2}}{{R+P}}={tex(P1)}$.", "One backward step of the scalar Riccati recursion with $A=B=1$."),
             step("N = 2", rf"$u_0=-\frac{{P_1}}{{R+P_1}}x_0={tex(u2)}$.", "The longer horizon changes the cost-to-go, so the first input differs (Q9a).")]
    return dict(prompt=prompt, expected=[float(u1), float(u2)], tolerance=1e-3, data={"q": q, "r": r, "p": p, "x0": x0},
                steps=steps, explanation=f"N=1: {num(u1)}, N=2: {num(u2)}.")


def v10(rng):
    x0 = rng.choice([5, 10, -5, -10, 5])
    w = rng.choice([1, 2, -1, -2, 3, 2])
    u0 = Fraction(-3 * x0, 5)
    x1 = x0 + u0 + w
    uo, uf = Fraction(-x0, 5), -x1 / 2
    def cost(u):
        return x0 ** 2 + u0 ** 2 + x1 ** 2 + u ** 2 + (x1 + u) ** 2
    jo, jf = cost(uo), cost(uf)
    prompt = (rf"Same setup as Midterm Q10 ($x_{{k+1}}=x_k+u_k$, plan $u_0^\star=-\tfrac35x_0,\ u_1^\star=-\tfrac15x_0$) with "
              rf"$x_0={x0}$ and disturbance $w_0={w}$. Give the realized costs [J open loop, J feedback].")
    steps = [step("First step", rf"$u_0={tex(u0)},\ \hat x_1={tex(x1)}$.", "Apply the planned input; the disturbance shifts the state."),
             step("Open loop", rf"$u_1={tex(uo)},\ \hat x_2={tex(x1 + uo)},\ J={tex(jo)}$.", "Uses the old plan."),
             step("Feedback", rf"$u_1=-\hat x_1/2={tex(uf)},\ \hat x_2={tex(x1 + uf)},\ J={tex(jf)}$.",
                  r"Minimize $u_1^2+(\hat x_1+u_1)^2$ from the measured state.")]
    return dict(prompt=prompt, expected=[float(jo), float(jf)], tolerance=1e-6, data={"x0": x0, "w": w}, steps=steps,
                explanation=f"Open loop {num(jo)}, feedback {num(jf)}.")


GENERATORS = {1: v1, 2: v2, 3: v3, 4: v4, 5: v5, 6: v6, 7: v7, 8: v8, 9: v9, 10: v10}


def build_variation(question, variant):
    if question not in GENERATORS or type(variant) is not int or not 0 <= variant <= 1_000_000:
        raise ValueError("Choose a valid midterm question and variant.")
    template = VARIATION_TEMPLATES[question - 1]
    if question == 10 and variant == 0:  # variant 0 reproduces the original midterm numbers
        body = v10_original()
    else:
        body = GENERATORS[question](random.Random(f"mq{question}:{variant}"))
    return {**template, **body, "variant": variant}


def v10_original():
    class Fixed(random.Random):
        def choice(self, seq):
            return 5 if 5 in seq else 2
    return v10(Fixed())
