"""Deterministic teaching models with explicit dimensions and discretization."""

import math
import numpy as np


def number(value, low, high, label):
    if type(value) not in {int,float} or not math.isfinite(value) or not low<=value<=high:
        raise ValueError(f"{label} must be between {low} and {high}.")
    return float(value)


def matrix(value, label):
    try:
        result=np.asarray(value,dtype=float)
    except (ValueError,TypeError) as error:
        raise ValueError(f"{label} must be a numerical matrix.") from error
    if result.ndim!=2 or not all(1<=size<=3 for size in result.shape) or not np.isfinite(result).all() or np.max(np.abs(result))>100:
        raise ValueError(f"{label} supports finite matrices up to 3 by 3 with entries at most 100 in magnitude.")
    return result


def exponential(value):
    """Scaling and squaring with an absolutely convergent matrix Taylor series."""
    norm=float(np.linalg.norm(value,1))
    squarings=max(0,math.ceil(math.log2(norm/.5))) if norm else 0
    scaled=value/(2**squarings)
    result=np.eye(len(value))
    term=result.copy()
    for k in range(1,80):
        term=term@scaled/k
        result+=term
        if np.linalg.norm(term,1)<1e-16:
            break
    for _ in range(squarings):
        result=result@result
    if not np.isfinite(result).all():
        raise ValueError("This model overflows the supported numerical range.")
    return result


def model(A,B,x0):
    A=matrix(A,"A")
    B=matrix(B,"B")
    x0=np.asarray(x0,dtype=float)
    if A.shape[0]!=A.shape[1] or B.shape!=(len(A),1) or x0.shape!=(len(A),) or not np.isfinite(x0).all() or np.max(abs(x0))>100:
        raise ValueError("Use square A, single-input column B and an initial-state vector of matching size, bounded by 100.")
    return A,B,x0


def discretize(A,B,x0,h,input_value,steps):
    A,B,x0=model(A,B,x0)
    h=number(h,.001,5,"Sampling period")
    u=number(input_value,-20,20,"Held input")
    if type(steps) is not int or not 1<=steps<=100:
        raise ValueError("Choose 1–100 steps.")
    n=len(A)
    block=np.zeros((n+1,n+1))
    block[:n,:n]=A
    block[:n,n:]=B
    transition=exponential(block*h)
    Az,Bz=transition[:n,:n],transition[:n,n:]
    Ae,Be=np.eye(n)+h*A,h*B
    euler,zoh=[x0.tolist()],[x0.tolist()]
    for _ in range(steps):
        euler.append((Ae@euler[-1]+Be[:,0]*u).tolist())
        zoh.append((Az@zoh[-1]+Bz[:,0]*u).tolist())
    fine=exponential(block*h/10)
    continuous=[x0.tolist()]
    for _ in range(steps*10):
        continuous.append((fine[:n,:n]@continuous[-1]+fine[:n,n]*u).tolist())
    if not np.isfinite(np.asarray(euler)).all() or not np.isfinite(np.asarray(continuous)).all():
        raise ValueError("The requested trajectory overflows the numerical range.")
    eig=np.linalg.eigvals(Ae)
    return {"euler_A":Ae.tolist(),"zoh_A":Az.tolist(),"zoh_B":Bz.tolist(),
            "euler":euler,"zoh":zoh,"continuous":continuous,"h":h,
            "euler_eigenvalues":[[float(v.real),float(v.imag)] for v in eig],
            "euler_stable":bool(np.all(np.abs(eig)<1-1e-12))}


def lqr(A,B,Q,R,P,x0,horizon):
    A,B,x0=model(A,B,x0)
    Q,P=matrix(Q,"Q"),matrix(P,"P")
    R=number(R,.001,1000,"Input weight")
    if type(horizon) is not int or not 1<=horizon<=100:
        raise ValueError("Choose a horizon from 1 to 100.")
    for weight in (Q,P):
        if weight.shape!=A.shape or not np.allclose(weight,weight.T) or min(np.linalg.eigvalsh(weight)) < -1e-10:
            raise ValueError("Q and P must be symmetric positive-semidefinite state weights.")
    gains=[None]*horizon
    values=[None]*horizon+[P]
    for k in range(horizon-1,-1,-1):
        next_value=values[k+1]
        gain=np.linalg.solve(np.array([[R]])+B.T@next_value@B,B.T@next_value@A)
        gains[k]=gain
        value=Q+A.T@next_value@A-A.T@next_value@B@gain
        if not np.isfinite(value).all() or not np.isfinite(gain).all():
            raise ValueError("This LQR setup exceeds the supported numerical range.")
        values[k]=(value+value.T)/2
    x=[x0.tolist()]
    u=[]
    cost=0.
    for gain in gains:
        state=np.array(x[-1])
        control=-float((gain@state)[0])
        cost+=float(state@Q@state+R*control**2)
        u.append(control)
        x.append((A@state+B[:,0]*control).tolist())
    cost+=float(np.array(x[-1])@P@np.array(x[-1]))
    return {"x":x,"u":u,"cost":cost,"effort":sum(v*v for v in u),
            "value_cost":float(x0@values[0]@x0),
            "gains":[k.tolist() for k in gains],"P":[p.tolist() for p in values]}


def grid_control(x0,horizon,q,r,umax,terminal_zero,disturbance,steps=8):
    x0=number(x0,-5,5,"Initial state")
    q=number(q,0,100,"State weight")
    r=number(r,.01,100,"Input weight")
    umax=number(umax,.25,2,"Input limit")
    disturbance=number(disturbance,-2,2,"First-step disturbance")
    if type(horizon) is not int or not 1<=horizon<=20 or type(terminal_zero) is not bool:
        raise ValueError("Choose a horizon from 1 to 20 and a terminal condition.")
    if type(steps) is not int or not 1<=steps<=20:
        raise ValueError("Choose 1–20 simulation steps.")
    if any(abs(value*4-round(value*4))>1e-8 for value in (x0,umax,disturbance)):
        raise ValueError("This grid model uses state, input and disturbance increments of 0.25.")
    states=np.arange(-20,21)
    controls=np.arange(-int(umax*4),int(umax*4)+1)
    value=np.where(states==0,0.,np.inf) if terminal_zero else (states/4)**2
    values=[value]
    policies=[]
    for _ in range(horizon):
        next_value=np.full(41,np.inf)
        policy=np.zeros(41,dtype=int)
        for i,state in enumerate(states):
            for control in controls:
                nxt=state+control
                if not -20<=nxt<=20:
                    continue
                candidate=q*(state/4)**2+r*(control/4)**2+value[nxt+20]
                if candidate<next_value[i]:
                    next_value[i]=candidate
                    policy[i]=control
        value=next_value
        values.append(value)
        policies.append(policy)
    values=list(reversed(values))
    policies=list(reversed(policies))
    trajectory=[x0]
    applied=[]
    predictions=[]
    feasible=True
    for step in range(steps):
        state=int(round(trajectory[-1]*4))
        if not -20<=state<=20 or not np.isfinite(values[0][state+20]):
            feasible=False
            break
        prediction=[state/4]
        plan=[]
        planned=state
        for k in range(horizon):
            action=int(policies[k][planned+20])
            plan.append(action/4)
            planned+=action
            prediction.append(planned/4)
        predictions.append({"x":prediction,"u":plan,"cost":float(values[0][state+20])})
        applied.append(plan[0])
        trajectory.append(trajectory[-1]+plan[0]+(disturbance if step==0 else 0))
    return {"feasible":feasible,"x":trajectory,"u":applied,"predictions":predictions,
            "states":(states/4).tolist(),"values":[[float(v) if np.isfinite(v) else None for v in row] for row in values],
            "horizon":horizon,"grid_step":.25}


def interval_sets(a,umax,target,xbound,disturbance,steps):
    a=number(a,.1,3,"Dynamics multiplier")
    umax=number(umax,0,3,"Input bound")
    target=number(target,0,5,"Target radius")
    xbound=number(xbound,.1,10,"State bound")
    disturbance=number(disturbance,0,2,"Disturbance radius")
    if type(steps) is not int or not 1<=steps<=30:
        raise ValueError("Choose 1–30 set iterations.")
    def predecessor(radius):
        if radius is None or radius<disturbance:
            return None
        return min(xbound,(radius-disturbance+umax)/a)
    controllable=[min(target,xbound)]
    invariant=[xbound]
    reachable=[min(target,xbound)]
    for _ in range(steps):
        controllable.append(predecessor(controllable[-1]))
        previous=invariant[-1]
        candidate=predecessor(previous)
        invariant.append(min(previous,candidate) if previous is not None and candidate is not None else None)
        reachable.append(min(xbound,a*reachable[-1]+umax+disturbance))
    intervals=lambda radii:[[-r,r] if r is not None else None for r in radii]
    return {"controllable":intervals(controllable),"invariant":intervals(invariant),"reachable":intervals(reachable)}


def linear_program(objective,bound):
    c=np.asarray(objective,dtype=float)
    if c.shape!=(2,) or not np.isfinite(c).all() or np.max(abs(c))>10:
        raise ValueError("Choose two finite objective coefficients between −10 and 10.")
    bound=number(bound,-5,5,"Diagonal constraint bound")
    polygon=[[-2,-2],[2,-2],[2,2],[-2,2]]
    clipped=[]
    for start,end in zip(polygon,polygon[1:]+polygon[:1]):
        f0=sum(start)-bound
        f1=sum(end)-bound
        if f0<=0:
            clipped.append(start)
        if (f0<=0)!=(f1<=0):
            t=f0/(f0-f1)
            clipped.append([start[i]+t*(end[i]-start[i]) for i in range(2)])
    if not clipped:
        return {"feasible":False,"vertices":[]}
    values=np.asarray(clipped)@c
    index=int(np.argmin(values))
    optimum=clipped[index]
    return {"feasible":True,"vertices":clipped,"optimum":optimum,"value":float(values[index]),
            "active":[name for name,slack in [
                ("x₁ ≥ −2",optimum[0]+2),("x₁ ≤ 2",2-optimum[0]),("x₂ ≥ −2",optimum[1]+2),
                ("x₂ ≤ 2",2-optimum[1]),("x₁ + x₂ ≤ b",bound-sum(optimum))] if abs(slack)<1e-8]}
