"""Authored mock-final questions (ids > 100) in the style of the Fall 2026 midterm.

These are AI-authored practice questions, NOT professor material. They target
course topics the midterm did not test (DP, batch QP, Riccati/DARE, recursive
feasibility, invariant sets, terminal design, Lyapunov, LP duality). Every
numerical answer is re-derived independently in test_finals.py.
"""
from math import sqrt

from mastery import step
from midterm import QUESTIONS

PHI = (1 + sqrt(5)) / 2


def q(points, title, topic, prompt, steps, rubric, data=None):
    return {"points": points, "title": title, "topic": topic, "prompt": prompt, "steps": steps,
            "rubric": rubric, "data": data or {}, "origin": "authored"}


FINAL_QUESTIONS = {
    101: q(8, "Dynamic programming by hand", "dp",
           r"Consider $x_{k+1}=x_k+u_k$ (no constraints) and $\min\ \sum_{k=0}^{1}(x_k^2+u_k^2)+x_2^2$. "
           r"(a) Use the Bellman recursion to find $J_1^\star(x)$ and $J_0^\star(x)$. (b) Give the optimal policies $u_0^\star(x)$, $u_1^\star(x)$. "
           r"(c) State the principle of optimality and explain why it justifies the backward recursion.",
           [step("Terminal cost", r"$J_2^\star(x)=x^2$.", "The recursion starts at the horizon with the terminal cost."),
            step("Stage 1", r"$J_1^\star(x)=\min_u x^2+u^2+(x+u)^2$; $2u+2(x+u)=0\Rightarrow u_1^\star=-x/2$, $J_1^\star(x)=\tfrac32x^2$.",
                 "Substitute the dynamics into the cost-to-go and minimize a strictly convex quadratic in $u$."),
            step("Stage 0", r"$J_0^\star(x)=\min_u x^2+u^2+\tfrac32(x+u)^2$; $2u+3(x+u)=0\Rightarrow u_0^\star=-\tfrac35x$, $J_0^\star=\tfrac85x^2$.",
                 r"Same pattern with the new cost-to-go. Check: $x_0=5$ gives $J_0^\star=40$, matching the nominal plan of Midterm Q10."),
            step("Principle of optimality", r"Tails of optimal trajectories are optimal for the tail problem.",
                 "So the optimal cost from any intermediate state can be computed once, backwards, and reused for every earlier decision.")],
           ["Correct terminal condition J₂ = x².", "J₁ = 1.5x² with u₁ = −x/2.", "J₀ = 1.6x² with u₀ = −0.6x.",
            "Principle of optimality stated and linked to the recursion."]),
    102: q(8, "Batch formulation with substitution", "batch",
           r"For $x_{k+1}=Ax_k+Bu_k$ with $A=\begin{bmatrix}1&1\\0&1\end{bmatrix}$, $B=\begin{bmatrix}0\\1\end{bmatrix}$, $N=2$: "
           r"(a) find $S^x,S^u$ with $\begin{bmatrix}x_0\\x_1\\x_2\end{bmatrix}=S^xx_0+S^u\begin{bmatrix}u_0\\u_1\end{bmatrix}$. "
           r"(b) With stage cost $x^\top Qx+u^\top Ru$ and terminal $x_2^\top Px_2$, write the cost as a QP in $U$ and give the Hessian.",
           [step("Stack the dynamics", r"$x_1=Ax_0+Bu_0$, $x_2=A^2x_0+ABu_0+Bu_1$.", "Substitute repeatedly; each state is affine in $x_0$ and the inputs."),
            step("Read off the matrices", r"$S^x=\begin{bmatrix}I\\A\\A^2\end{bmatrix}=\begin{bmatrix}1&0\\0&1\\1&1\\0&1\\1&2\\0&1\end{bmatrix}$, "
                 r"$S^u=\begin{bmatrix}0&0\\B&0\\AB&B\end{bmatrix}=\begin{bmatrix}0&0\\0&0\\0&0\\1&0\\1&0\\1&1\end{bmatrix}$.",
                 r"$AB=\begin{bmatrix}1\\1\end{bmatrix}$. The block lower-triangular structure reflects causality."),
            step("QP", r"$J=U^\top HU+2x_0^\top FU+x_0^\top Yx_0$, $H=S^{u\top}\bar QS^u+\bar R$, $F=S^{x\top}\bar QS^u$, $\bar Q=\mathrm{blkdiag}(Q,Q,P)$, $\bar R=\mathrm{blkdiag}(R,R)$.",
                 r"Plug $X=S^xx_0+S^uU$ into $X^\top\bar QX+U^\top\bar RU$. $H\succ0$ when $R\succ0$, so the QP is strictly convex.")],
           ["Correct S^x.", "Correct S^u including AB = [1,1]ᵀ.", "QP Hessian H = S^uᵀQ̄S^u + R̄ with correct block weights (P on last block).",
            "Notes convexity / H ≻ 0."],
           data={"Sx": [[1, 0], [0, 1], [1, 1], [0, 1], [1, 2], [0, 1]], "Su": [[0, 0], [0, 0], [0, 0], [1, 0], [1, 0], [1, 1]]}),
    103: q(10, "Riccati recursion and the DARE", "infinite-lqr",
           r"Scalar system $x_{k+1}=2x_k+u_k$, $Q=R=1$. (a) With $N=2$ and $P_N=0$, compute $P_1,P_0$ and the first gain ($u_0=F_0x_0$). "
           r"(b) Solve the DARE for $P_\infty$ and give $F_\infty$ and the closed-loop pole. (c) Is the closed loop stable even though $A$ is unstable?",
           [step("Recursion", r"$P_k=Q+A^2P_{k+1}-\frac{A^2P_{k+1}^2}{R+P_{k+1}}$.", "Scalar Riccati difference equation with $B=1$."),
            step("(a) Two steps", r"$P_2=0\Rightarrow P_1=1$, $P_0=1+4-\tfrac{4}{2}=3$; $F_0=-\frac{AP_1}{R+P_1}=-1$.",
                 r"The gain at time $k$ uses $P_{k+1}$."),
            step("(b) DARE", r"$P=1+4P-\frac{4P^2}{1+P}\Rightarrow P^2-4P-1=0\Rightarrow P_\infty=2+\sqrt5\approx4.236$.",
                 "Take the positive (stabilizing) root."),
            step("Gain and pole", r"$F_\infty=-\frac{2P_\infty}{1+P_\infty}=-\frac{1+\sqrt5}{2}\approx-1.618$, $A+F_\infty=\frac{2}{3+\sqrt5}\approx0.382$.",
                 r"$|0.382|<1$: stabilizable and detectable ($Q\succ0$), so the infinite-horizon LQR stabilizes the unstable plant.")],
           ["Correct recursion formula.", "P₁ = 1, P₀ = 3, F₀ = −1.", "P∞ = 2+√5 from the quadratic.", "F∞ ≈ −1.618 and pole ≈ 0.382 with stability argument."],
           data={"P_inf": 2 + sqrt(5)}),
    104: q(10, "Recursive feasibility proof", "mpc-feasibility",
           r"MPC uses the nominal model $x^+=f(x,u)$ with $f(0,0)=0$, constraints $x\in\mathcal X$, $u\in\mathcal U$ with $0\in\mathcal X$, $0\in\mathcal U$, and terminal constraint $x_N=0$. "
           r"(a) Prove that if the MPC problem is feasible at $x(0)$ and the plant equals the model, it is feasible for all $t\ge0$. "
           r"(b) Give one reason the proof fails if the plant is $x^+=f(x,u)+w$ with $w\neq0$.",
           [step("Setup", r"Let $U_0^\star=\{u_0^\star,\dots,u_{N-1}^\star\}$ be optimal at $x(0)$ with predicted states $x_0,\dots,x_N=0$.", "Assume feasibility at time 0."),
            step("Candidate at $t=1$", r"$\tilde U=\{u_1^\star,\dots,u_{N-1}^\star,0\}$.", "Shift the plan and append the input that keeps the origin fixed."),
            step("Check constraints", r"$x(1)=x_1$ exactly; the shifted states/inputs satisfy the constraints; $f(0,0)=0$ keeps $x_N=0$ and $0\in\mathcal U$, $0\in\mathcal X$.",
                 "Exact model means the realized state equals the predicted one."),
            step("Induction", "A feasible candidate exists at every step, so the optimal problem is feasible for all $t$.", ""),
            step("(b) Disturbance", r"$x(1)=x_1+w\neq x_1$: the shifted plan may violate constraints or fail to reach $x_N=0$.",
                 "The nominal proof needs the realized state to match the prediction; robust MPC tightens constraints to handle this.")],
           ["States exact-model and initial-feasibility assumptions.", "Constructs the shifted sequence with appended 0.",
            "Verifies every constraint including terminal, using f(0,0)=0 and 0∈U.", "Concludes by induction.", "Identifies prediction mismatch under disturbance."]),
    105: q(10, "Pre sets and the maximal control invariant set", "invariance",
           r"System $x^+=2x+u$ with $|x|\le10$, $|u|\le1$. (a) Compute $\mathrm{Pre}(\mathcal X)\cap\mathcal X$. "
           r"(b) Iterate $\Omega_{k+1}=\mathrm{Pre}(\Omega_k)\cap\Omega_k$ from $\Omega_0=\mathcal X$ and find $\mathcal C_\infty$. (c) Is $\mathcal C_\infty$ finitely determined by this iteration?",
           [step("Pre of an interval", r"$\mathrm{Pre}([-c,c])=\{x:\exists|u|\le1,\ |2x+u|\le c\}=\{|x|\le\tfrac{c+1}{2}\}$.",
                 r"Use the input to pull $2x$ back toward the interval: the best $u$ is $-\mathrm{sign}(x)$."),
            step("(a)", r"$c=10\Rightarrow[-5.5,5.5]$.", r"Intersecting with $\mathcal X$ changes nothing here."),
            step("(b) Iterate", r"$c_{k+1}=\frac{c_k+1}{2}$: $10,5.5,3.25,2.125,\dots\to1$, so $\mathcal C_\infty=[-1,1]$.",
                 r"Fixed point $c=(c+1)/2$. Check: on $[-1,1]$ take $u=-x$, then $x^+=x$."),
            step("(c)", r"No: $c_k=1+9/2^k>1$ for every $k$, so the iteration only converges asymptotically.",
                 "Finite determinedness requires $\\Omega_{k+1}=\\Omega_k$ at some finite $k$.")],
           ["Correct Pre formula with the input bound.", "[−5.5, 5.5] in (a).", "Recursion c_{k+1}=(c_k+1)/2 and limit [−1,1] with an invariance check.",
            "Correct finite-determinedness conclusion."], data={"limit": 1.0}),
    106: q(8, "Lyapunov functions and MPC stability", "lyapunov",
           r"(a) State the three conditions a function $V$ must satisfy to be a Lyapunov function for $x(k+1)=g(x(k))$, $g(0)=0$, and show $V(x)=x^2$ works for $g(x)=0.5x$. "
           r"(b) List the three assumptions of the MPC stability theorem in lecture and name the Lyapunov function used. "
           r"(c) Why can MPC be recursively feasible but not asymptotically stable?",
           [step("(a) Conditions", r"$V(0)=0$; $V(x)>0$ for $x\neq0$; $V(g(x))-V(x)<0$ for $x\neq0$.", "Continuity of $V$ is also assumed."),
            step("(a) Check", r"$V(0.5x)-V(x)=0.25x^2-x^2=-0.75x^2<0$.", "Strict decrease away from the origin."),
            step("(b) Assumptions", "Positive-definite stage cost; terminal set invariant under a local law with constraints satisfied; terminal cost is a Lyapunov function on $\\mathcal X_f$ with decrease at least the stage cost.",
                 r"Then $J_0^\star$ is a Lyapunov function: $J_0^\star(x(1))-J_0^\star(x(0))\le-q(x(0),u_0^\star)$."),
            step("(c) Feasible is not convergent", "Feasibility only says a solution exists; without cost decrease the state can orbit (undamped oscillator, $N=1$).",
                 "Lecture example: closed loop stays feasible but circles forever.")],
           ["Three Lyapunov conditions.", "Correct decrease computation.", "All three MPC assumptions and J₀* as the Lyapunov function.",
            "Explains feasibility ≠ stability with an example."]),
    107: q(8, "Terminal set and cost design", "invariance",
           r"For $x^+=2x+u$, $|x|\le10$, $|u|\le1$, $Q=R=1$, use the design rule from lecture: $P=P_\infty$ and $\mathcal X_f$ = maximal positive invariant set of $x^+=(A+BF_\infty)x$ subject to the constraints. "
           r"Using $F_\infty$ from the DARE ($\approx-1.618$), compute $\mathcal X_f$ and explain why the terminal assumptions hold.",
           [step("Closed loop", r"$x^+=(2+F_\infty)x\approx0.382x$.", "From the DARE solution."),
            step("Constraint set for the LQR law", r"$|F_\infty x|\le1\iff|x|\le1/1.618\approx0.618$; also $|x|\le10$.",
                 "The input constraint is the binding one."),
            step("Invariance", r"$|0.382x|\le|x|$, so $\mathcal X_f=[-0.618,0.618]$ is positive invariant.",
                 "The contracting closed loop never leaves a symmetric interval, so no further intersection is needed."),
            step("Assumptions", r"In $\mathcal X_f$ the law is admissible and $P_\infty x^{+2}-P_\infty x^2=-(Q+F_\infty^2R)x^2$.",
                 "The DARE gives exact cost decrease equal to the stage cost, so assumption 3 holds with equality.")],
           ["Correct closed-loop pole.", "Input constraint gives |x| ≤ 1/|F∞|.", "Invariance argument.", "Links the DARE to the terminal cost decrease."],
           data={"xf": 1 / PHI}),
    108: q(6, "LP duality", "duality",
           r"Primal: $\min x_1+x_2$ s.t. $x_1+2x_2\ge2$, $2x_1+x_2\ge2$, $x\ge0$. (a) Write the dual. (b) Solve both and verify strong duality and complementary slackness.",
           [step("Dual", r"$\max\ 2y_1+2y_2$ s.t. $y_1+2y_2\le1$, $2y_1+y_2\le1$, $y\ge0$.",
                 r"For $\min c^\top x$ s.t. $Ax\ge b, x\ge0$ the dual is $\max b^\top y$ s.t. $A^\top y\le c, y\ge0$."),
            step("Primal optimum", r"Both constraints active: $x^\star=(\tfrac23,\tfrac23)$, value $\tfrac43$.", "Intersect the two lines; check vertices $(0,2),(2,0)$ give 2."),
            step("Dual optimum", r"$y^\star=(\tfrac13,\tfrac13)$, value $\tfrac43$.", r"Both dual constraints tight because $x^\star>0$."),
            step("Complementary slackness", r"$y_i^\star>0$ and primal constraints active; $x_j^\star>0$ and dual constraints tight.", "Equal values certify optimality of both.")],
           ["Correct dual.", "Primal optimum and value.", "Dual optimum and value.", "Complementary slackness verified."]),
}


def question_points(question):
    if question in FINAL_QUESTIONS:
        return FINAL_QUESTIONS[question]["points"]
    if 1 <= question <= len(QUESTIONS):
        return QUESTIONS[question - 1][0]
    raise ValueError("Unknown exam question.")
