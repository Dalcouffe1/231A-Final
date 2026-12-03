"""Question boundaries in source PDF points, measured down from each page's top."""

from fractions import Fraction
from math import isclose

EXAM = "Midterm/ME_C231A_Midterm_F26.pdf"
EXAM_HASH = "cf0889f7471d89d411ec9a0ef318e73e5b76a079057808e64f2034ce17d3ded4"
QUESTIONS = [
    (6, "Euler stability", [(2, 69, 160)], [2],
     ["Write the Euler transition matrix.", "A triangular matrix has its eigenvalues on the diagonal. Apply the open unit disk condition to both."],
     "The eigenvalues are 1 − 0.1Tₛ and 1 − 0.5Tₛ. Their strict unit-disk conditions give 0 < Tₛ < 20 and 0 < Tₛ < 4. Intersect the intervals."),
    (6, "Continuous and discrete equilibria", [(2, 400, 506), (3, 70, 87)], [2, 3],
     ["Set the vector field to zero in continuous time. Set the next state equal to the current state in discrete time.", "Use the first equation to eliminate the second state, then factor the remaining polynomial."],
     "In continuous time x₂ = x₁ and x₂ = x₁², giving (0,0) and (1,1). The discrete map instead yields x₂ = 2x₁ and x₁² = 2x₂, giving (0,0) and (4,8)."),
    (3, "Euler and ZOH trajectories", [(4, 69, 659)], [4],
     ["Identify what stays constant between the plotted sampling instants.", "Which discretization reproduces the continuous dynamics exactly at the sample instants?"],
     "A is ZOH because its points match the sampled continuous path. Under held inputs, ZOH integrates the linear dynamics exactly over each interval. Euler approximates each interval by one step using the initial slope."),
    (12, "Norms and linear programming", [(5, 70, 186), (5, 559, 592)], [5, 6],
     ["Draw the ℓ∞ ball around the origin and the ℓ₁ contours around (1,2).", "For each absolute value in the objective, introduce an upper bound and replace the absolute-value inequality by two affine inequalities."],
     "The square [−1,1]² first meets the diamond centered at (1,2) at radius 1 and point (1,1). Minimize t₁ + t₂ subject to −t₁ ≤ x₁ − 1 ≤ t₁, −t₂ ≤ x₂ − 2 ≤ t₂, and −1 ≤ xᵢ ≤ 1. The epigraph bounds are tight at an optimum because their coefficients in the objective are positive."),
    (8, "Mixed-integer site selection", [(7, 70, 230)], [7],
     ["Precompute every site-to-customer distance.", "Use a one-hot binary selection, or exclude sites that exceed the distance cap before selecting one."],
     "Let dᵢⱼ = ‖pᵢ − qⱼ‖₂ and choose binary zᵢ. Minimize Σᵢ zᵢΣⱼ dᵢⱼ² subject to Σᵢ zᵢ = 1 and zᵢdᵢⱼ ≤ Dₘₐₓ for every pair. The integer feasible domain is generally nonconvex."),
    (9, "Convexity and KKT", [(8, 70, 183), (8, 229, 247)], [8],
     ["Compute the Hessians of both functions.", "Use one nonnegative multiplier for the inequality and differentiate the Lagrangian with respect to both variables."],
     "Both Hessians are diag(2,0), so the program is convex for every θ. L = x₁² + θx₂ + u(x₁² − x₂). Require x₁² − x₂ ≤ 0, u ≥ 0, u(x₁² − x₂) = 0, 2x₁(1 + u) = 0, and θ − u = 0. If θ < 0, the program is convex and unbounded below."),
    (6, "Duality and sensitivity", [(9, 70, 225), (9, 246, 319)], [9],
     ["A relaxation enlarges the feasible set.", "For the zero multiplier, check the original primal–dual pair against the relaxed KKT conditions."],
     "The relaxed value is at most the original value. Relax g₁ as the candidate for improvement. With a differentiable value function, its local derivative in that relaxation direction is −4. Relaxing g₂ leaves the KKT certificate valid and the value unchanged. A strictly positive returned multiplier alone does not guarantee strict improvement when multipliers are nonunique, for example if both constraints coincide."),
    (7, "CFTOC tuning and limits", [(10, 70, 705), (11, 70, 130)], [10, 11],
     ["Compare plots B and C through their acceleration, then look for the plot with the largest penalty on velocity.", "Bound the input itself and the difference between neighboring inputs."],
     "The official matching is (i) B, (ii) C, (iii) A. With the same Q, raising R penalizes total squared control more. The third tuning weights velocity much more heavily relative to position. Add |uₖ| ≤ uₘₐₓ for k = 0,…,T−1 and |uₖ₊₁ − uₖ| ≤ Δuₘₐₓ for k = 0,…,T−2. Include k = 0 relative to u₋₁ if that prior input is known and must be respected."),
    (6, "Finite-horizon optimal control", [(11, 286, 485), (11, 532, 656)], [11],
     ["The terminal penalty lands at a different state when the horizon changes.", "Compare the two sequences under the same N-step cost."],
     "Changing the horizon changes the cost-to-go and generally the first input. The truncated longer sequence is feasible for the shorter problem. Since the N-step optimum minimizes Jₙ over all feasible N-step sequences, its Jₙ cannot exceed the truncated sequence’s Jₙ."),
    (11, "Open-loop and feedback control", [(12, 70, 362), (12, 627, 644), (12, 663, 695)], [12],
     ["Compute the measured disturbed state before choosing u₁.", "After eliminating x̂₂, differentiate the one-step objective in u₁."],
     "The initial action is −3 and x̂₁ = 4. The open-loop action is −1, giving x̂₂ = 3 and J = 60. Feedback minimizes u₁² + (4 + u₁)², so u₁ = −2, x̂₂ = 2 and J = 58. Only the feedback action uses the new measurement."),
]

READABLE_PROMPTS = (
    "For x dot = A x with A = [[−0.1, 0], [4, −0.5]], find the positive sampling times for which the Euler discretization is asymptotically stable.",
    "Let f(z₁,z₂) = (z₂ − z₁, z₁² − z₂). (a) Find the equilibria of x dot = f(x). (b) Find the equilibria of x[k+1] = f(x[k]).",
    "A two-state continuous LTI system is driven by a scalar input held constant between sampling times, starting at the origin. Figure 1 gives the input and continuous trajectory. Figure 2 gives the two discrete trajectories from sampled inputs. Assign Euler and zero-order hold to A and B and justify. The original figures are included in the excerpt.",
    "Minimize the one-norm of x − (1,2) subject to the infinity norm of x being at most 1. (a) Plot the feasible set and at least three objective level curves, and identify an optimizer. (b) Reformulate as a linear program.",
    "One warehouse must be located at one of K available sites pᵢ, with L customers at qⱼ in the plane. Minimize the sum of squared distances and cap the maximum customer distance by D max. Formulate the optimization and say whether it is convex.",
    "Minimize x₁² + θx₂ subject to x₁² − x₂ ≤ 0, with fixed real θ. (a) Is it convex? Justify. (b) Give the Lagrangian and KKT conditions.",
    "Minimize f(x) subject to g₁(x) ≤ 0, g₂(x) ≤ 0 and h(x) = 0. (a) Relate the original and relaxed optima when one bound becomes ε > 0. (b) Assume convexity and necessary and sufficient KKT conditions. Given multipliers 4 and 0 on the two inequalities, which bound would you relax to improve the value, and why?",
    "A cart has Euler dynamics p[k+1] = p[k] + Tₛ v[k], v[k+1] = v[k] + Tₛ u[k]. Minimize the sum of state and input quadratic stages over 50 steps from (5,0) to (0,0). (a) Match tunings diag(100,10) with R = 0.2, diag(100,10) with R = 1, and diag(10,100) with R = 1 to the three plots in the excerpt. (b) Formulate bounds on acceleration magnitude and per-step acceleration change.",
    "Consider a single-input linear system with finite-horizon quadratic state, input and terminal costs, with Q and P positive semidefinite and R positive. (a) Do horizons N and 2N generally give the same initial control from the same initial state? Explain. (b) Compare J evaluated over N steps for the N-step optimum versus the first N inputs of the 2N-step optimum.",
    "A two-step scalar integrator minimizes the sum of all squared states and inputs. The nominal input pair is (−3x₀/5, −x₀/5). There is an additive disturbance w₀ after applying the first input and the resulting state is measured. At the second step, option 1 uses the original plan and option 2 reoptimizes the remaining squared stage and terminal cost. (a) With x₀ = 5 and w₀ = 2, give the second input, reached state and realized total cost for each option. (b) Which costs less? (c) Identify which is open loop and which uses feedback.",
)


def render_prompts(body, output):
    import pypdfium2 as pdfium

    document = pdfium.PdfDocument(body)
    output.mkdir(parents=True, exist_ok=True)
    for number, (_, _, bands, _, _, _) in enumerate(QUESTIONS, 1):
        for part, (page, top, bottom) in enumerate(bands, 1):
            source = document[page - 1]
            bitmap = source.render(scale=2.5, crop=(33, 792 - bottom, 33, top))
            bitmap.to_pil().save(output / f"{number}-{part}.webp", lossless=True)


EULER_CASES = [(0.25, 1), (0.4, 0.125), (0.75, 2), (0.625, 0.5), (0.3125, 0.25)]


def euler_variation(index):
    if type(index) is not int or index < 0:
        raise ValueError("Invalid variation.")
    a, b = EULER_CASES[index % len(EULER_CASES)]
    return {"a": a, "b": b, "cutoff": 2 / max(a, b)}


def grade_cutoff(answer, cutoff):
    if not isinstance(answer, str) or not 0 < len(answer.strip()) <= 32:
        raise ValueError("Enter a decimal or fraction with up to 32 characters.")
    if any(char not in "0123456789+-./ " for char in answer):
        raise ValueError("Enter a decimal or fraction, for example 2.5 or 5/2.")
    try:
        value = float(Fraction(answer.strip()))
    except (ValueError, ZeroDivisionError) as error:
        raise ValueError("Enter a valid decimal or fraction.") from error
    return isclose(value, cutoff, rel_tol=1e-6, abs_tol=1e-8)
