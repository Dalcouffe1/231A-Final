"""Small analytic practice families. Numeric solutions are deterministic."""
import json
import math
from fractions import Fraction
from midterm import euler_variation
from mastery import VARIATION_TEMPLATES, build_variation


TEMPLATES=[
    {"id":"euler-cutoff","topic":"euler","title":"Sampling-time cutoff","difficulty":"Foundation","type":"number"},
    {"id":"equilibrium-points","topic":"equilibria","title":"Find discrete fixed points","difficulty":"Exam core","type":"matrix"},
    {"id":"norm-optimum","topic":"norms","title":"Closest point in a box","difficulty":"Exam core","type":"matrix"},
    {"id":"kkt-multiplier","topic":"kkt","title":"Solve a KKT certificate","difficulty":"Exam core","type":"number"},
    {"id":"relaxation","topic":"duality","title":"Reason about a relaxation","difficulty":"Foundation","type":"choice"},
    {"id":"input-rate","topic":"cftoc","title":"Model a rate limit","difficulty":"Foundation","type":"choice"},
    {"id":"lqr-gain","topic":"lqr","title":"Derive the first LQR gain","difficulty":"Exam core","type":"number"},
    {"id":"bellman-value","topic":"dp","title":"Compute a one-step value","difficulty":"Exam core","type":"number"},
    {"id":"terminal-proof","topic":"mpc-feasibility","title":"Prove recursive feasibility","difficulty":"Advanced","type":"proof"},
    {"id":"invariant-proof","topic":"invariance","title":"Verify control invariance","difficulty":"Advanced","type":"proof"},
]


TEMPLATES += VARIATION_TEMPLATES


def build_problem(template_id,variant):
    variation=next((t for t in VARIATION_TEMPLATES if t["id"]==template_id),None)
    if variation:
        return build_variation(variation["question"],variant)
    template=next((t for t in TEMPLATES if t["id"]==template_id),None)
    if not template or type(variant) is not int or not 0<=variant<=1_000_000:
        raise ValueError("Choose a valid problem family and variant.")
    k=variant%5
    result={**template,"variant":variant}
    if template_id=="euler-cutoff":
        case=euler_variation(k)
        result.update(prompt=f"A triangular continuous-time state matrix has diagonal entries −{case['a']} and −{case['b']}. Give the upper endpoint of the open positive Euler stability interval.",
                      expected=case["cutoff"], explanation="For each positive decay rate a, impose |1−ah|<1. The tightest bound is h<2/max(a).")
    elif template_id=="equilibrium-points":
        c=k+1
        result.update(prompt=f"The discrete map is f(x)=(x₂−{c}x₁, x₁²−x₂). Find all fixed points. Enter one row per point as a JSON array, for example [[0,0],[a,b]].",
                      expected=[[0,0],[2*(c+1),2*(c+1)**2]],unordered=True,
                      explanation="The fixed-point equations give x₂=(c+1)x₁ and x₁²=2x₂. Thus x₁(x₁−2(c+1))=0.")
    elif template_id=="norm-optimum":
        a,b=2+k,3+k
        result.update(prompt=f"Minimize ‖x−({a},{b})‖₁ subject to ‖x‖∞≤1. Give the optimizer as [x₁,x₂].",
                      expected=[1,1],explanation="Both target coordinates exceed 1. Each absolute-value term strictly decreases as its coordinate increases throughout the box, so both optimal coordinates are 1.")
    elif template_id=="kkt-multiplier":
        theta=k+2
        result.update(prompt=f"Minimize x₁²+{theta}x₂ subject to x₁²−x₂≤0. With L=f+λg, find the optimal nonnegative multiplier λ.",
                      expected=theta,explanation="Stationarity with respect to x₂ requires θ−λ=0. Taking x=(0,0) and λ=θ>0 satisfies all KKT conditions and certifies global optimality.")
    elif template_id=="relaxation":
        result.update(prompt="A minimization problem is feasible with a finite minimum. One inequality bound is relaxed while the objective is unchanged. What must hold for the new optimal value, allowing an infimum?",
                      choices=["It is at most the old value.","It is strictly lower.","It is unchanged.","It is at least the old value."],
                      expected="0",explanation="The original feasible set is contained in the relaxed set. Taking an infimum over a larger set cannot increase the value.")
    elif template_id=="input-rate":
        result.update(prompt="With u₋₁ known and a maximum per-step input change Δ, which condition enforces the rate bound for all planned actions?",
                      choices=["|uₖ|≤Δ for k=0,…,N−1.","|uₖ−uₖ₋₁|≤Δ for k=0,…,N−1.","uₖ≤Δ for k=0,…,N−1.","Σuₖ²≤Δ."],
                      expected="1",explanation="A rate limit bounds the difference between consecutive inputs. The known u₋₁ supplies the first reference.")
    elif template_id=="lqr-gain":
        r=Fraction(k+1)
        p1=1+r/(r+1)
        gain=p1/(r+p1)
        result.update(prompt=f"For x⁺=x+u, horizon 2, Q=1, R={int(r)}, and terminal weight P₂=1, compute K₀ in u₀=−K₀x₀.",
                      expected=float(gain),explanation=f"P₁=1+R/(R+1)={p1}. Then K₀=P₁/(R+P₁)={gain}.")
    elif template_id=="bellman-value":
        x=k+2
        result.update(prompt=f"For x⁺=x+u with no constraints, minimize x²+u²+(x+u)² at x={x}. Give the minimum cost.",
                      expected=1.5*x*x,explanation="Differentiate in u to get 4u+2x=0. At u=−x/2 the cost is (3/2)x².")
    elif template_id=="terminal-proof":
        result.update(prompt="For an exact nominal model with f(0,0)=0, admissible origin and terminal equality x_N=0, outline the recursive-feasibility proof starting from a feasible state.",
                      expected=None,explanation="Shift the optimal sequence by one step and append zero. The measured successor matches the predicted next state under the exact model, the retained states and controls satisfy their constraints, and the appended action leaves the terminal state at the origin.",
                      rubric=["State exact-model and initial-feasibility assumptions.","Shift the remaining N−1 actions and append zero.","Show each retained state/input is admissible.","Use f(0,0)=0 and origin admissibility for the new terminal step.","Conclude a feasible candidate exists at the successor and iterate."])
    else:
        a=2+k
        result.update(prompt=f"For x⁺=x+u, |u|≤1, show that S=[−{a},{a}] is control invariant. State an admissible choice of u for every x∈S.",
                      expected=None,explanation="Choose u=0 everywhere. It satisfies the input bound and gives x⁺=x∈S.",
                      rubric=["Quantify over every x in S.","Specify an admissible input as a function of x.","Check the input bound.","Show the successor belongs to S."])
    return result


def grade_problem(problem,answer):
    if not isinstance(answer,str) or not 1<=len(answer.strip())<=20000:
        raise ValueError("Submit an answer of up to 20,000 characters.")
    kind=problem["type"]
    correct=None
    try:
        if kind=="number":
            if len(answer)>40 or any(c not in "0123456789+-./ " for c in answer):
                raise ValueError
            actual=float(Fraction(answer.strip()))
            correct=math.isclose(actual,problem["expected"],rel_tol=problem.get("tolerance",1e-6),abs_tol=1e-8)
        elif kind=="matrix":
            actual=json.loads(answer)
            expected=problem["expected"]
            if problem.get("unordered"):
                actual=sorted(actual);expected=sorted(expected)
            def flatten(value):
                if isinstance(value,list):
                    return [item for child in value for item in flatten(child)]
                if type(value) not in {int,float} or not math.isfinite(value):
                    raise ValueError
                return [value]
            if not isinstance(actual,list) or len(actual)!=len(expected):
                correct=False
            elif problem.get("unordered") and any(not isinstance(row,list) or len(row)!=2 for row in actual):
                correct=False
            else:
                values,targets=flatten(actual),flatten(expected)
                correct=len(values)==len(targets) and all(math.isclose(a,b,rel_tol=problem.get("tolerance",1e-6),abs_tol=1e-8) for a,b in zip(values,targets))
        elif kind=="choice":
            if answer not in {str(i) for i in range(len(problem["choices"]))}:
                raise ValueError
            correct=answer==problem["expected"]
    except (ValueError,TypeError,ZeroDivisionError,OverflowError) as error:
        raise ValueError("Enter a valid decimal or fraction, a JSON array, or a listed option as requested.") from error
    return {"correct":correct,"explanation":problem["explanation"],"expected":problem["expected"],
            "rubric":problem.get("rubric",[]),"steps":problem.get("steps",[])}
