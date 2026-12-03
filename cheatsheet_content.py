"""Four-page cheat sheet (ME C231A final). Each page <= 9,000 characters (builder limit).
Edit freely in the app's Cheat Sheet page; this file only seeds version 1."""

PAGE1 = r"""## 1 · State space, equilibria, linearization
CT: $\dot x=f(x,u)$, DT: $x_{k+1}=f(x_k,u_k)$. LTI: $\dot x=A_cx+B_cu$, $x_{k+1}=Ax_k+Bu_k$, $y=Cx+Du$.
Equilibrium $(\bar x,\bar u)$: CT $f(\bar x,\bar u)=0$; DT $f(\bar x,\bar u)=\bar x$ (NOT $f=0$!). Same $f$ ⇒ different points (Q2: CT (0,0),(1,1); DT (0,0),(4,8)).
Recipe: use the linear equation to eliminate a variable, factor out $\bar x_1$, every root is a point.
Linearize at an equilibrium: $\delta x=x-\bar x$, $\delta u=u-\bar u$
$$A=\left.\tfrac{\partial f}{\partial x}\right|_{\bar x,\bar u},\ B=\left.\tfrac{\partial f}{\partial u}\right|_{\bar x,\bar u},\ \delta\dot x\approx A\delta x+B\delta u$$
Jacobian row $i$ = gradient of $f_i$. Model valid only near $(\bar x,\bar u)$; input is the deviation $\delta u$.
## 2 · Stability (eigenvalues)
CT LTI asymptotically stable ⇔ all $\mathrm{Re}\,\lambda_i(A_c)<0$. DT ⇔ all $|\lambda_i(A)|<1$ (open unit disk).
Triangular/diagonal ⇒ eigenvalues on the diagonal; off-diagonal terms don't matter.
2×2: $\lambda^2-\mathrm{tr}(A)\lambda+\det A=0$. DT 2×2 stable (Jury) ⇔ $|\det A|<1$ and $|\mathrm{tr}A|<1+\det A$.
Nonlinear: linearization stable (strict) ⇒ equilibrium locally asymptotically stable; marginal case inconclusive.
## 3 · Discretization (sampling time Ts)
Forward Euler: $\dot x(kT_s)\approx\frac{x_{k+1}-x_k}{T_s}$ ⇒ $A=I+T_sA_c,\ B=T_sB_c$. Eigenvalues $1+T_s\lambda_c$.
Euler stable ⇔ $|1+T_s\lambda_c|<1$ for all modes. Real $\lambda_c=-a<0$: $0<T_s<2/a$ ⇒ $T_s<2/\max_i a_i$ (fastest mode limits). Complex: $T_s<-2\,\mathrm{Re}\lambda_c/|\lambda_c|^2$. Pure imaginary ⇒ Euler never stable.
Q1: diag $(-0.1,-0.5)$ ⇒ $T_s<20$ and $T_s<4$ ⇒ $T_s\in(0,4)$.
ZOH (input held constant on $[kT_s,(k+1)T_s)$):
$$A=e^{A_cT_s},\quad B=\Big(\int_0^{T_s}e^{A_c\tau}d\tau\Big)B_c$$
($B=A_c^{-1}(A-I)B_c$ if $A_c$ invertible.)
Trick: $\exp\!\Big(\begin{bmatrix}A_c&B_c\\0&0\end{bmatrix}T_s\Big)=\begin{bmatrix}A&B\\0&I\end{bmatrix}$. Scalar $\dot x=-ax+bu$: $A=e^{-aT_s}$, $B=\frac{b}{a}(1-e^{-aT_s})$.
Double integrator: $A=\begin{bmatrix}1&T_s\\0&1\end{bmatrix}$, ZOH $B=\begin{bmatrix}T_s^2/2\\T_s\end{bmatrix}$, Euler $B=\begin{bmatrix}0\\T_s\end{bmatrix}$.
ZOH is EXACT at sample times for piecewise-constant inputs and preserves stability ($|e^{\lambda T_s}|<1$ iff $\mathrm{Re}\lambda<0$). Euler error $O(T_s^2)$/step, can destabilize. Q3: samples on the CT curve ⇒ ZOH; drifting ⇒ Euler.
$e^{At}$ via eigen-decomp $Ve^{\Lambda t}V^{-1}$ or Laplace $\mathcal L^{-1}\{(sI-A)^{-1}\}$; nilpotent: $e^{Nt}=I+Nt$.
## 4 · Optimization vocabulary
$\min f(x)$ s.t. $g_i(x)\le0,\ h_j(x)=0$. Feasible set $\mathcal X$; infeasible ⇒ $p^\star=+\infty$; unbounded ⇒ $p^\star=-\infty$.
min vs inf: $\inf$ always exists (maybe $\pm\infty$); a minimizer may not exist (e.g. $\inf_{x>0}x=0$).
Active at $x^\star$: $g_i(x^\star)=0$. Redundant: removing it doesn't change $\mathcal X$. Implicit constraints = domain of $f$.
Local vs global: for convex problems every local min is global; strictly convex $f$ ⇒ unique minimizer.
Program types: LP (affine $f$, affine constraints), QP (convex quadratic $f$, affine constraints), NLP, MIP (some integer variables, nonconvex), feasibility problem ($f\equiv0$).
## 5 · Norms & LP reformulation
$\|x\|_1=\sum|x_i|$ (diamond ball), $\|x\|_2$ (circle), $\|x\|_\infty=\max|x_i|$ (square).
Key fact: $|a|\le t\iff -t\le a\le t$ (two affine inequalities).
$\min\|Ax-b\|_1$ → $\min\ \mathbf 1^\top t$ s.t. $-t\le Ax-b\le t$.
$\min\|Ax-b\|_\infty$ → $\min\ t$ s.t. $-t\mathbf 1\le Ax-b\le t\mathbf 1$.
$\min\max_i(a_i^\top x+b_i)$ → $\min t$ s.t. $a_i^\top x+b_i\le t\ \forall i$ (convex piecewise-linear).
Constraint $\|x\|_\infty\le r\iff -r\le x_i\le r$. $\|x\|_1\le r\iff \exists s:\ -s\le x\le s,\ \mathbf 1^\top s\le r$.
Why epigraph works: $t$ has positive cost ⇒ at the optimum $t=|\cdot|$ (tight).
Q4: $\min\|x-(1,2)\|_1$ s.t. $\|x\|_\infty\le1$ ⇒ $x^\star=(1,1)$, $p^\star=1$ (diamond first touches the square). Box + separable 1-norm ⇒ clip each coordinate.
Graphical LP: draw $\mathcal X$, level sets $c^\top x=\gamma$, slide in $-c$ direction; optimum at a vertex (or a whole edge ⇒ multiple optima).
## 6 · Mixed-integer modeling
Binary $z\in\{0,1\}$: choose one of $K$: $\sum z_i=1$. Precompute data ($d_{ij}=\|p_i-q_j\|$) ⇒ objective linear in $z$.
Conditional constraint: $z_i d_{ij}\le D$ (Q5), or big-M: $g(x)\le M(1-z)$ active only if $z=1$.
Logic: $z_1\le z_2$ (1 ⇒ 2); $z_1+z_2\le1$ (not both); product $w=zx$ with $|x|\le M$: $-Mz\le w\le Mz$, $-M(1-z)\le w-x\le M(1-z)$.
Integer feasible set is NONCONVEX (midpoint of two binary points isn't binary) ⇒ MIP not convex; LP relaxation $z\in[0,1]$ gives a lower bound.
## Worked: pendulum linearization
$\ddot\theta=-\frac gl\sin\theta-b\dot\theta+u$, $x=(\theta,\dot\theta)$. Equilibria ($u=0$): $\sin\bar\theta=0$ ⇒ $(0,0)$, $(\pi,0)$.
$A=\begin{bmatrix}0&1\\-\frac gl\cos\bar\theta&-b\end{bmatrix}$, $B=\begin{bmatrix}0\\1\end{bmatrix}$: down $\cos=1$ ⇒ stable; up $\cos=-1$ ⇒ $\det A<0$ ⇒ real eigenvalue $>0$ ⇒ unstable.
## Worked: oscillator discretization
$A_c=\begin{bmatrix}0&1\\-\omega^2&0\end{bmatrix}$, $\lambda=\pm i\omega$. Euler: $|1+i\omega T_s|=\sqrt{1+\omega^2T_s^2}>1$ ⇒ unstable for EVERY $T_s$. ZOH: $e^{\pm i\omega T_s}$ on the unit circle (marginal, exact).
ZOH maps poles $z=e^{sT_s}$; small $T_s$ ⇒ all poles near $z=1$; large $T_s$ (ZOH) still stable but coarse.
## More MIP patterns
Either–or ($x\le2$ OR $x\ge5$): $x\le2+Mz$, $x\ge5-M(1-z)$. Fixed cost: $0\le x\le Mz$, cost $cz$. At most $k$ of $n$: $\sum z_i\le k$.
"""

PAGE2 = r"""## 7 · Convexity
Set $C$ convex: $\theta x+(1-\theta)y\in C$, $\theta\in[0,1]$. Function convex: $f(\theta x+(1-\theta)y)\le\theta f(x)+(1-\theta)f(y)$.
Tests: $f''\ge0$; $\nabla^2f(x)\succeq0\ \forall x$ (twice diff.); 1st-order $f(y)\ge f(x)+\nabla f(x)^\top(y-x)$.
2×2 $\begin{bmatrix}a&b\\b&c\end{bmatrix}\succeq0\iff a\ge0,\ c\ge0,\ ac-b^2\ge0$ ($\succ0$: $a>0$, $ac-b^2>0$). Eigenvalues all ≥0 ⇔ PSD.
Convex: affine, norms, $x^2$, $e^{ax}$, $-\log x$, $\max$ of convex, $x^\top Qx$ with $Q\succeq0$, $\|Ax-b\|_2^2$.
Preserved: nonneg. sums, composition with affine $f(Ax+b)$, pointwise max/sup. Sets: intersections, affine images, sublevel sets $\{f\le\alpha\}$ of convex $f$, halfspaces, polyhedra, balls.
Convex PROBLEM: convex $f$, convex $g_i\le0$, AFFINE $h_j=0$. (Nonlinear equality ⇒ generally nonconvex.) $\max$ concave = $\min$ convex.
Q6: $x_1^2+\theta x_2$ and $x_1^2-x_2$ both Hessian $\mathrm{diag}(2,0)\succeq0$ ⇒ convex for every $\theta$ (linear term has zero Hessian).
Pitfalls: $x^3$, $\sin x$, $x_1x_2$ not convex; $g\ge0$ with convex $g$ is NOT a convex constraint; a feasible set can be convex even if written with a nonconvex function — check the set.
## 8 · Optimality conditions
Unconstrained: necessary $\nabla f=0$, $\nabla^2f\succeq0$; sufficient (local) $\nabla f=0$, $\nabla^2f\succ0$; convex: $\nabla f=0$ ⇔ global min.
Lagrangian $L(x,u,v)=f(x)+\sum u_ig_i(x)+\sum v_jh_j(x)$, $u\ge0$, $v$ free.
KKT (4 conditions):
1 Primal feas.: $g_i(x^\star)\le0$, $h_j(x^\star)=0$
2 Dual feas.: $u_i^\star\ge0$
3 Comp. slackness: $u_i^\star g_i(x^\star)=0$ (each $i$)
4 Stationarity: $\nabla f(x^\star)+\sum u_i^\star\nabla g_i(x^\star)+\sum v_j^\star\nabla h_j(x^\star)=0$
Necessary under a constraint qualification (e.g. LICQ, Slater for convex); sufficient if convex. Convex + Slater ⇒ KKT ⇔ optimal.
Slater: ∃ strictly feasible $x$ ($g_i(x)<0$, $h(x)=0$).
Solve by cases: guess active set ($u_i>0$ ⇒ $g_i=0$; inactive ⇒ $u_i=0$), solve stationarity, check $u\ge0$ and feasibility. Reject cases that violate either.
Q6 solved: $\partial_{x_2}$: $\theta-u=0$ ⇒ $u^\star=\theta$; $\theta>0$ ⇒ active, $2x_1(1+u)=0$ ⇒ $x^\star=(0,0)$; $\theta<0$ ⇒ no KKT point, unbounded.
## 9 · Duality
Dual function $d(u,v)=\inf_xL(x,u,v)$ (always concave). Dual: $\max_{u\ge0,v}d(u,v)=d^\star$.
Weak duality $d^\star\le p^\star$ always. Strong ($d^\star=p^\star$): convex + Slater; always for feasible LPs. Gap $p^\star-d^\star\ge0$.
LP pairs: $\min c^\top x$ s.t. $Ax\ge b,\ x\ge0$ ↔ $\max b^\top y$ s.t. $A^\top y\le c,\ y\ge0$.
$\min c^\top x$ s.t. $Ax=b,\ x\ge0$ ↔ $\max b^\top v$ s.t. $A^\top v\le c$. $\min c^\top x$ s.t. $Ax\le b$ ↔ $\max -b^\top u$ s.t. $A^\top u+c=0,\ u\ge0$.
QP $\min\frac12x^\top Hx+f^\top x$ s.t. $Ax\le b$, $H\succ0$: $x(u)=-H^{-1}(f+A^\top u)$,
$$d(u)=-\tfrac12(f+A^\top u)^\top H^{-1}(f+A^\top u)-b^\top u,\quad u\ge0$$
Recipe: write $L$, minimize over $x$ (set $\nabla_xL=0$; if $L$ linear in $x$, coefficient must be 0 else $d=-\infty$ ⇒ dual constraint).
## 10 · Sensitivity (Q7)
Relax $g_i(x)\le\epsilon$, $\epsilon>0$: feasible set grows ⇒ $p^\star_\epsilon\le p^\star$ (always).
Local: $p^\star(\epsilon)\approx p^\star-u_i^\star\epsilon$; equality $h=\delta$: $\approx p^\star-v^\star\delta$. Large $u_i$ = expensive constraint.
$u_i^\star>0$ ⇒ active, relaxing helps. $u_i^\star=0$ ⇒ old $(x^\star,u^\star,v^\star)$ still satisfies relaxed KKT ⇒ value unchanged (convex). Q7: relax $g_1$ ($u_1=4$), not $g_2$ ($u_2=0$).
Caveat: nonunique multipliers (e.g. duplicate constraints) ⇒ derivative info is one-sided.
Tightening ($\epsilon<0$): $p^\star$ can only rise; may become infeasible.
## 11 · Quick checks before submitting
Units/dimensions of matrices · strict vs non-strict inequalities ($T_s>0$!) · DT fixed point uses $f(x)=x$ · state convex? justify with Hessian/definition · list ALL four KKT conditions with $u\ge0$ · LP must have affine objective AND constraints · state index ranges ($k=0,\dots,N-1$).
## Worked KKT example
$\min x_1^2+x_2^2$ s.t. $g=2-x_1-x_2\le0$. $L=x_1^2+x_2^2+u(2-x_1-x_2)$.
Stationarity: $2x_1-u=0$, $2x_2-u=0$ ⇒ $x_1=x_2=u/2$.
Case $u=0$: $x=0$ infeasible ✗. Case active: $x_1+x_2=2$ ⇒ $x^\star=(1,1)$, $u^\star=2\ge0$ ✓, $p^\star=2$.
Check sensitivity: $x_1+x_2\ge2-\epsilon$ ⇒ $p^\star_\epsilon=\frac{(2-\epsilon)^2}2\approx2-2\epsilon=p^\star-u^\star\epsilon$ ✓.
## Worked LP dual
$\min x_1+x_2$ s.t. $x_1+2x_2\ge2$, $2x_1+x_2\ge2$, $x\ge0$. Dual: $\max 2y_1+2y_2$ s.t. $y_1+2y_2\le1$, $2y_1+y_2\le1$, $y\ge0$.
Primal $x^\star=(\frac23,\frac23)$, dual $y^\star=(\frac13,\frac13)$, both $=\frac43$ (strong duality). CS: $x^\star>0$ ⇒ dual constraints tight; $y^\star>0$ ⇒ primal constraints active.
## Worked QP dual
$\min\frac12x^2$ s.t. $1-x\le0$: $L=\frac12x^2+u(1-x)$ ⇒ $x=u$ ⇒ $d(u)=u-\frac12u^2$ ⇒ $u^\star=1$, $d^\star=\frac12=p^\star$ at $x^\star=1$.
## Convexity quick tests
$x_1^2+x_1x_2+x_2^2$: $\nabla^2=\begin{bmatrix}2&1\\1&2\end{bmatrix}$, eigenvalues 1, 3 ⇒ convex. $x_1x_2$: $\begin{bmatrix}0&1\\1&0\end{bmatrix}$, eigenvalues $\pm1$ ⇒ neither. $\|Ax-b\|_2^2$: $2A^\top A\succeq0$ ⇒ convex. $\{x:x_1x_2\ge1,x>0\}$ is convex (set!) though $x_1x_2$ isn't.
"""

PAGE3 = r"""## 12 · CFTOC
$$J_0^\star(x_0)=\min_{U_0}\ p(x_N)+\sum_{k=0}^{N-1}q(x_k,u_k)$$
s.t. $x_{k+1}=f(x_k,u_k)$, $x_k\in\mathcal X$, $u_k\in\mathcal U$, $x_N\in\mathcal X_f$, $x_0=x(0)$.
Quadratic: $q=x^\top Qx+u^\top Ru$ ($Q\succeq0$, $R\succ0$), $p=x^\top Px$. 1/∞-norm costs ⇒ LP; 2-norm ⇒ QP.
Feasible set $\mathcal X_0$ = initial states with a feasible input sequence.
Tuning (Q8): larger $R$ ⇒ smaller/smoother inputs, slower convergence; larger weight on a state ⇒ that state kept small (e.g. heavy velocity weight ⇒ slow creep). $T$ too short with $x_T=0$ and $|u|\le u_{\max}$ ⇒ may be infeasible.
Input limits: $|u_k|\le u_{\max}$, $k=0..N-1$. Rate: $|u_{k+1}-u_k|\le\Delta u_{\max}$, $k=0..N-2$ (or $|u_k-u_{k-1}|$, $k=0..N-1$ with known $u_{-1}$). As linear inequalities: $2N+2(N-1)$.
## 13 · Batch approach
Without substitution: $z=[x_1..x_N,u_0..u_{N-1}]$, dynamics as equality constraints $A_{eq}z=b_{eq}(x_0)$ — sparse, bigger.
With substitution: $X=S^xx_0+S^uU$, $X=[x_0;..;x_N]$,
$$S^x=\begin{bmatrix}I\\A\\ \vdots\\A^N\end{bmatrix},\ S^u=\begin{bmatrix}0&\cdots&0\\B&&\vdots\\AB&B&\\ \vdots&&\ddots\\A^{N-1}B&\cdots&B\end{bmatrix}$$
$J=X^\top\bar QX+U^\top\bar RU$, $\bar Q=\mathrm{blkdiag}(Q,..,Q,P)$, $\bar R=\mathrm{blkdiag}(R,..,R)$:
$J=U^\top HU+2x_0^\top FU+x_0^\top Yx_0$, $H=S^{u\top}\bar QS^u+\bar R\succ0$, $F=S^{x\top}\bar QS^u$, $Y=S^{x\top}\bar QS^x$.
Unconstrained: $U^\star=-H^{-1}F^\top x_0$, $J^\star=x_0^\top(Y-FH^{-1}F^\top)x_0$. Constraints $\to G U\le w+Ex_0$ (QP, dense).
Batch = open-loop sequence from $x_0$; same optimal cost as DP for the nominal problem.
## 14 · Dynamic programming
Principle of optimality: tails of optimal trajectories are optimal for the tail problem.
$J_N^\star(x)=p(x)$ and
$$J_k^\star(x)=\min_{u\in\mathcal U}\ q(x,u)+J_{k+1}^\star(f(x,u))$$
s.t. $f(x,u)\in\mathcal X_{k+1}$.
$\mathcal X_N=\mathcal X_f$, $\mathcal X_k=\{x\in\mathcal X:\exists u\in\mathcal U,\ f(x,u)\in\mathcal X_{k+1}\}=\mathrm{Pre}(\mathcal X_{k+1})\cap\mathcal X$.
Gives a state-feedback POLICY $u_k^\star=\mu_k(x)$ (closed loop) vs batch's open-loop numbers. Grids: curse of dimensionality.
Hand recipe: substitute dynamics into $J_{k+1}$, minimize in $u$ (derivative = 0, then clip to $\mathcal U$ if constrained & convex 1-D), keep $J_k$ as a function of $x$.
Example $x^+=x+u$, $q=x^2+u^2$, $p=x^2$, $N=2$: $J_1=\frac32x^2$ ($u=-x/2$), $J_0=\frac85x^2$ ($u=-\frac35x$). $x_0=5$: $J_0=40$.
## 15 · Finite-horizon LQR (Riccati)
$P_N=P$; for $k=N-1..0$:
$$F_k=-(B^\top P_{k+1}B+R)^{-1}B^\top P_{k+1}A,\quad u_k^\star=F_kx_k$$
$$P_k=A^\top P_{k+1}A+Q-A^\top P_{k+1}B(B^\top P_{k+1}B+R)^{-1}B^\top P_{k+1}A$$
$J_k^\star(x)=x^\top P_kx$, $J_0^\star=x_0^\top P_0x_0$. Gains are time-varying.
Scalar ($A=a,B=b$): $F_k=-\frac{abP_{k+1}}{b^2P_{k+1}+R}$, $P_k=Q+a^2P_{k+1}-\frac{a^2b^2P_{k+1}^2}{b^2P_{k+1}+R}=Q+\frac{a^2RP_{k+1}}{b^2P_{k+1}+R}$.
Horizon matters (Q9a): $u_0^{\star,N}\ne u_0^{\star,2N}$ in general (e.g. $N=1$: $-x_0/2$; $N=2$: $-\frac35x_0$ for $x^+=x+u$, $Q=R=P=1$).
Q9b: $J_N(u^{\star,N})\le J_N(u^{\star,2N}_{0:N-1})$ — truncated sequence is feasible, $u^{\star,N}$ minimizes $J_N$.
With $P=0$, $Q\succeq0$: $J_N^\star(x)\le J_{N+1}^\star(x)$ (monotone in $N$).
## 16 · Infinite-horizon LQR
DARE: $P_\infty=A^\top P_\infty A+Q-A^\top P_\infty B(B^\top P_\infty B+R)^{-1}B^\top P_\infty A$, $F_\infty=-(B^\top P_\infty B+R)^{-1}B^\top P_\infty A$.
Exists & $A+BF_\infty$ stable if $(A,B)$ stabilizable and $(Q^{1/2},A)$ detectable. Get it by iterating Riccati to convergence; scalar: solve the quadratic, take $P>0$.
Example $x^+=2x+u$, $Q=R=1$: $P^2-4P-1=0$ ⇒ $P_\infty=2+\sqrt5$, $F_\infty\approx-1.618$, pole $\approx0.382$.
Constrained infinite-horizon: no closed form ⇒ MPC approximates it. Constrained 2-norm CFTOC: $U^\star(x_0)$ continuous piecewise affine, $J^\star$ convex piecewise quadratic (explicit MPC).
## 17 · Open loop vs closed loop (Q10)
Open loop: apply the precomputed sequence regardless of measurements. Closed loop/feedback: recompute from the measured state.
Q10 ($x_0=5$, $w_0=2$): $u_0=-3$, $\hat x_1=4$. Open: $u_1=-1$, $\hat x_2=3$, $J=60$. Feedback: $\min u^2+(4+u)^2$ ⇒ $u_1=-2$, $\hat x_2=2$, $J=58$. Without disturbance both agree (Bellman).
## Worked batch = Q10 plan
$x^+=x+u$, $N=2$, $Q=R=P=1$: $S^x=\begin{bmatrix}1\\1\\1\end{bmatrix}$, $S^u=\begin{bmatrix}0&0\\1&0\\1&1\end{bmatrix}$, $H=S^{u\top}S^u+I=\begin{bmatrix}3&1\\1&2\end{bmatrix}$, $F=\begin{bmatrix}2&1\end{bmatrix}$.
$U^\star=-H^{-1}F^\top x_0=-\frac15\begin{bmatrix}2&-1\\-1&3\end{bmatrix}\begin{bmatrix}2\\1\end{bmatrix}x_0=-\begin{bmatrix}3/5\\1/5\end{bmatrix}x_0$ ✓ (same as DP/Riccati: $P_2=1$, $P_1=\frac32$, $P_0=\frac85$).
## Worked constrained DP sets
$x^+=x+u$, $|u|\le1$, $N=2$, $x_N=0$: $\mathcal X_2=\{0\}$, $\mathcal X_1=\mathrm{Pre}(\{0\})=[-1,1]$, $\mathcal X_0=[-2,2]$. From $x_0=2$: $u=(-1,-1)$ only; $x_0=3$ infeasible.
## 1-norm / ∞-norm CFTOC as LP
Stage $\|Qx_k\|_1+\|Ru_k\|_1$ → $\min\sum\mathbf 1^\top(\epsilon^x_k+\epsilon^u_k)$ s.t. $-\epsilon^x_k\le Qx_k\le\epsilon^x_k$, $-\epsilon^u_k\le Ru_k\le\epsilon^u_k$ + dynamics/constraints. ∞-norm: one scalar $\epsilon$ per stage.
Linear cost ⇒ optimal input often bang-bang/ at constraint vertices; 2-norm ⇒ smoother.
"""

PAGE4 = r"""## 18 · RHC / MPC
At each $t$: MEASURE $x(t)$ → SOLVE CFTOC from $x_{0|t}=x(t)$ → if infeasible STOP → APPLY $u(t)=u_{0|t}^\star$ only → $t\!+\!1$, repeat. Notation $x_{k|t}$ = prediction $k$ steps ahead made at $t$.
Implicit feedback law $u(t)=\pi_N(x(t))$. Online = solve QP each step; offline/explicit = precompute PWA map.
What can go wrong with short $N$ and no terminal ingredients: (1) loss of feasibility (double-integrator example: feasible now, infeasible at $t=2$), (2) no stability — FEASIBLE ≠ CONVERGENT (oscillator, $N=1$: circles forever).
Fix: terminal cost $p$ and terminal set $\mathcal X_f$ that mimic the infinite tail.
## 19 · Sets
Autonomous $x^+=g(x)$, controlled $x^+=f(x,u)$, constraints $x\in\mathcal X$, $u\in\mathcal U$.
$\mathrm{Pre}(S)=\{x:g(x)\in S\}$ or $\{x:\exists u\in\mathcal U,\ f(x,u)\in S\}$. $\mathrm{Suc}(S)=\{g(x):x\in S\}$ or $\{f(x,u):x\in S,u\in\mathcal U\}$.
Linear, $S=\{Hx\le h\}$: $\mathrm{Pre}(S)=\{x:HAx\le h\}$ (autonomous); with inputs: project $\{(x,u):HAx+HBu\le h,\ H_uu\le h_u\}$ onto $x$. $\mathrm{Suc}(S)=AS\oplus B\mathcal U$ (Minkowski sum).
Positive invariant $\mathcal O$: $x\in\mathcal O\Rightarrow g(x)\in\mathcal O$ ⇔ $\mathcal O\subseteq\mathrm{Pre}(\mathcal O)$. Maximal $\mathcal O_\infty$.
Control invariant $\mathcal C$: $\forall x\in\mathcal C\ \exists u\in\mathcal U:\ f(x,u)\in\mathcal C$ ⇔ $\mathcal C\subseteq\mathrm{Pre}(\mathcal C)$. Maximal $\mathcal C_\infty$.
Algorithm: $\Omega_0=\mathcal X$, $\Omega_{k+1}=\mathrm{Pre}(\Omega_k)\cap\Omega_k$; stop when $\Omega_{k+1}=\Omega_k$ (finitely determined); may only converge asymptotically.
N-step controllable set to $S$: $\mathcal K_0=S$, $\mathcal K_{i+1}=\mathrm{Pre}(\mathcal K_i)\cap\mathcal X$. Reachable: $\mathcal R_0=\mathcal X_0$, $\mathcal R_{i+1}=\mathrm{Suc}(\mathcal R_i)\cap\mathcal X$.
MPC feasible set $\mathcal X_0=\mathcal K_N(\mathcal X_f)$. Rank test $[B\ AB\cdots A^{n-1}B]$ ignores constraints.
Scalar example $x^+=2x+u$, $|u|\le1$: $\mathrm{Pre}([-c,c])=[-\frac{c+1}2,\frac{c+1}2]$; from $|x|\le10$: $10,5.5,3.25,\dots\to\mathcal C_\infty=[-1,1]$ (not finitely determined). Check: $u=-x$ keeps $x$.
Interval tricks: $x^+=ax+u$, $|u|\le\bar u$, $S=[-c,c]$, $a>0$: $\mathrm{Pre}(S)=[-\frac{c+\bar u}{a},\frac{c+\bar u}{a}]$. Disturbance $|w|\le\bar w$: robust Pre uses $c-\bar w$.
## 20 · Recursive feasibility (proof template)
Assume exact model, feasible at $x(0)$, optimal $U^\star=\{u_0^\star..u_{N-1}^\star\}$, states $x_0..x_N\in\mathcal X_f$.
At $x(1)=x_1$ (no disturbance) candidate $\tilde U=\{u_1^\star,..,u_{N-1}^\star,v(x_N)\}$.
Check: shifted states/inputs satisfy constraints; $v(x_N)\in\mathcal U$ and $f(x_N,v(x_N))\in\mathcal X_f$ because $\mathcal X_f$ is control/positive invariant under $v$ with constraints satisfied. Feasible ⇒ induction ⇒ feasible ∀t.
$\mathcal X_f=\{0\}$: append $u=0$, needs $f(0,0)=0$, $0\in\mathcal X,\mathcal U$. Small $\mathcal X_f$ ⇒ small feasible set; larger $N$ enlarges it.
Disturbance breaks it: $x(1)=x_1+w\ne x_1$ ⇒ tighten constraints (robust MPC).
## 21 · Lyapunov & MPC stability
$x^+=g(x)$, $g(0)=0$. Lyapunov stable: ∀ε∃δ: $\|x_0\|<\delta\Rightarrow\|x_k\|<\epsilon$. Asymptotically: also $x_k\to0$.
Lyapunov function on $\Omega$: continuous, $V(0)=0$, $V(x)>0$ ($x\ne0$), $V(g(x))-V(x)<0$ ($x\ne0$) ⇒ asymptotic stability in $\Omega$ (global if $\Omega=\mathbb R^n$, $V$ radially unbounded). Sufficient only. Linear: $V=x^\top Px$, $P\succ0$, $A^\top PA-P\prec0$.
MPC theorem — assume: (1) stage cost $q$ positive definite; (2) $\mathcal X_f$ invariant under local law $v(x)$, constraints satisfied in $\mathcal X_f$; (3) terminal cost $p$ Lyapunov on $\mathcal X_f$: $p(f(x,v(x)))-p(x)\le-q(x,v(x))$.
⇒ $\mathcal X_0$ positive invariant (recursive feasibility) and origin asymptotically stable; $V=J_0^\star$:
$$J_0^\star(x(1))-J_0^\star(x(0))\le-q(x(0),u_0^\star)<0$$
Proof: cost of shifted candidate = $J_0^\star(x_0)-q(x_0,u_0^\star)-p(x_N)+q(x_N,v)+p(f(x_N,v))\le J_0^\star(x_0)-q(x_0,u_0^\star)$ by (3); optimal ≤ candidate.
$\mathcal X_f=\{0\}$, $p=0$: assumptions hold trivially.
## 22 · Terminal design (linear, quadratic)
1 Unconstrained LQR: $P_\infty,F_\infty$ from DARE. 2 Terminal cost $P=P_\infty$. 3 $\mathcal X_f=\mathcal O_\infty$ of $x^+=(A+BF_\infty)x$ s.t. $x\in\mathcal X$, $F_\infty x\in\mathcal U$.
Then in $\mathcal X_f$ MPC = LQR and (3) holds with equality. Ex: $x^+=2x+u$, $|u|\le1$: $\mathcal X_f=\{|x|\le1/1.618\approx0.618\}$.
Region of attraction without terminal set may be larger but hard to characterize.
## 23 · Tracking / offset-free
Target $(x_s,u_s)$: $\begin{bmatrix}A-I&B\\C&0\end{bmatrix}\begin{bmatrix}x_s\\u_s\end{bmatrix}=\begin{bmatrix}0\\r\end{bmatrix}$; penalize $x-x_s$, $u-u_s$ (or $\Delta u$). Constant disturbance $d$: augment $d^+=d$, estimate, recompute target ⇒ zero offset if #d = #outputs.
## 24 · Exam strategy
4 of 10 midterm Qs repeat verbatim: Q1 $(0,4)$ · Q2 points · Q3 A=ZOH B=Euler · Q4 $(1,1)$+LP · Q5 binary $z$ MILP, nonconvex · Q6 convex+KKT · Q7 $p_\epsilon^\star\le p^\star$, relax $g_1$ · Q8 i-B, ii-C, iii-A + rate limits · Q9 no; ≤ · Q10 60 vs 58, open vs closed.
Proofs: state assumptions → construct candidate → verify each constraint → conclude (induction / Lyapunov).
## Robust & learning MPC (no dedicated lecture yet)
Robust: $x^+=Ax+Bu+w$, $w\in\mathcal W$. Constraints must hold for all $w$: robust Pre $\{x:\exists u,\ Ax+Bu+w\in S\ \forall w\}=\mathrm{Pre}(S\ominus\mathcal W)$ (Pontryagin difference). Tube MPC: nominal plan + ancillary feedback, tightened constraints $\mathcal X\ominus\mathcal E$.
Learning MPC (Rosolia–Borrelli, iterative tasks): terminal set = sampled safe set $\mathcal{SS}$ (stored states of earlier successful trajectories; control invariant), terminal cost = realized cost-to-go $Q(x)$ from data ⇒ recursive feasibility and non-increasing iteration cost.
## MPC tuning knobs
$N$ ↑: larger feasible set, closer to infinite horizon, more computation. $Q/R$ as in LQR. $P=P_\infty$ ⇒ locally LQR. Soft constraints: $x\le\bar x+s$, $s\ge0$, add $\rho\|s\|$ to cost ⇒ avoids infeasibility from noise (exact penalty if $\rho$ > multiplier).
Explicit MPC: $u^\star(x)$ PWA over polyhedral critical regions — lookup instead of online QP.
"""

PAGES = [PAGE1, PAGE2, PAGE3, PAGE4]

if __name__ == "__main__":
    for i, page in enumerate(PAGES, 1):
        print(i, len(page))
