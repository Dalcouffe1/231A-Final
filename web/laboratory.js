export async function laboratoryPage({main, request, esc, kind}) {
  const names={modeling:"Modeling",optimization:"Optimization",lqr:"LQR",dp:"Dynamic programming",mpc:"MPC",sets:"Reachability and invariance"};
  if(!names[kind]) kind="modeling";
  const numeric=(id,label,value,step,min,max)=>`<div><label for="${id}">${label}</label><input id="${id}" type="number" value="${value}" step="${step}" min="${min}" max="${max}" required></div>`;
  const json=(id,label,value)=>`<div><label for="${id}">${label}</label><input id="${id}" value="${esc(JSON.stringify(value))}" required></div>`;
  const fields={
    modeling:`${json("A","Continuous A",[[-.1,0],[4,-.5]])}${json("B","Input column B",[[0],[1]])}${json("x0","Initial state",[1,0])}
      ${numeric("h","Sampling period",1,.001,.001,5)}${numeric("input","Held scalar input",0,.25,-20,20)}${numeric("steps","Sample steps",20,1,1,100)}`,
    lqr:`${json("A","Discrete A",[[1,1],[0,1]])}${json("B","Input column B",[[0],[1]])}${json("x0","Initial state",[5,0])}
      ${json("Q","State weight Q",[[1,0],[0,1]])}${json("P","Terminal weight P",[[1,0],[0,1]])}${numeric("R","Input weight R",1,.001,.001,1000)}${numeric("horizon","Horizon",10,1,1,100)}`,
    optimization:`${json("objective","Objective coefficients c",[-1,-.5])}${numeric("bound","Constraint bound b",1,.1,-5,5)}`,
    dp:`${numeric("x0","Initial state",2,.25,-5,5)}${numeric("horizon","Horizon",4,1,1,20)}${numeric("q","State weight Q",1,.1,0,100)}
      ${numeric("r","Input weight R",1,.01,.01,100)}${numeric("umax","Input magnitude bound",1,.25,.25,2)}
      <div><label for="terminal">Terminal condition</label><select id="terminal"><option value="zero">State equals zero</option><option value="cost">Quadratic terminal cost x²</option></select></div>`,
    sets:`${numeric("a","Dynamics multiplier a",1,.1,.1,3)}${numeric("umax","Input magnitude bound",1,.25,0,3)}
      ${numeric("target","Initial / target interval radius",1,.25,0,5)}${numeric("xbound","State constraint radius",5,.1,.1,10)}
      ${numeric("disturbance","Disturbance radius",0,.25,0,2)}${numeric("steps","Set iterations",8,1,1,30)}`
  };
  fields.mpc=fields.dp+numeric("disturbance","Disturbance after first action",.5,.25,-2,2);
  const descriptions={
    modeling:"Compare the continuous response with Euler and ZOH for an LTI model under a constant input. Matrices support up to three states and one input.",
    lqr:"Compute unconstrained finite-horizon LQR by Riccati recursion. State trajectories, inputs and the value-function cost are computed from the same model.",
    optimization:"Minimize cᵀx over −2 ≤ x₁,x₂ ≤ 2 and x₁+x₂ ≤ b. Move the diagonal bound and objective to inspect the feasible polygon and active constraints.",
    dp:"Solve the finite-state Bellman recursion for x⁺ = x+u on the 0.25 grid, with |x| ≤ 5 and a finite input grid. Infinite cost marks states that cannot meet the terminal condition.",
    mpc:"Apply the first optimized action, measure the disturbed state, and resolve. This integrator uses states and inputs on a 0.25 grid and |x| ≤ 5. Its optimum is over those grid controls.",
    sets:"Compute symmetric intervals for x⁺ = ax+u+w under |u| ≤ uₘₐₓ and |x| ≤ xₘₐₓ. For robust predecessors, one control must keep every disturbance in the target."
  };
  main.innerHTML=`<h1>Control Lab</h1><nav class="actions" aria-label="Engineering explorers">${Object.entries(names).map(([id,name])=>`<a class="button secondary" href="#lab/${id}" aria-current="${id===kind}">${name}</a>`).join("")}</nav>
    <section class="section"><h2>${names[kind]}</h2><p>${descriptions[kind]}</p>
    <form id="simulation"><div class="form-pair">${fields[kind]}</div><div class="bar"><button>Run simulation</button></div></form>
    <p role="status" id="simulation-status"></p></section><div id="simulation-results"></div>`;
  const form=main.querySelector("#simulation");
  let result;
  let running=false;
  function context(canvas) {
    const width=canvas.clientWidth||800,height=canvas.clientHeight||350;
    canvas.width=width*devicePixelRatio;canvas.height=height*devicePixelRatio;
    const ctx=canvas.getContext("2d");ctx.scale(devicePixelRatio,devicePixelRatio);
    const style=getComputedStyle(main);
    ctx.fillStyle=style.getPropertyValue("--surface");ctx.fillRect(0,0,width,height);
    ctx.strokeStyle=style.getPropertyValue("--line");ctx.fillStyle=style.color;
    ctx.font="12px Segoe UI";
    return {ctx,width,height,style};
  }
  let colors=["#216b50","#b44f20","#3f68b0","#8767a8","#297b80"];
  function plot(id,series,xLabel="Step",yLabel="Value") {
    const canvas=main.querySelector("#"+id);
    const {ctx,width,height,style}=context(canvas);
    const values=series.flatMap(s=>s.data.filter(p=>p[1]!==null && Number.isFinite(p[1])));
    if(!values.length) return;
    const xlo=Math.min(...values.map(p=>p[0])),xhi=Math.max(xlo+1,...values.map(p=>p[0]));
    const ymin=Math.min(0,...values.map(p=>p[1])),ymax=Math.max(0,...values.map(p=>p[1]));
    const span=Math.max(1e-8,ymax-ymin), ylo=ymin-.08*span,yhi=ymax+.08*span;
    const x=value=>55+(value-xlo)/(xhi-xlo)*(width-85);
    const y=value=>height-60-(value-ylo)/(yhi-ylo)*(height-90);
    ctx.lineWidth=1;
    for(let i=0;i<=4;i++){
      const value=ylo+(yhi-ylo)*i/4, row=y(value);
      ctx.strokeStyle=style.getPropertyValue("--line");
      ctx.beginPath();ctx.moveTo(55,row);ctx.lineTo(width-30,row);ctx.stroke();
      ctx.fillStyle=style.color;ctx.fillText(Number(value.toPrecision(3)),3,row+4);
      const column=xlo+(xhi-xlo)*i/4;
      ctx.fillText(Number(column.toPrecision(3)),x(column)-8,height-38);
    }
    series.forEach((s,index)=>{
      ctx.beginPath();let connected=false;
      for(const point of s.data){
        if(point[1]===null || !Number.isFinite(point[1])){connected=false;continue;}
        if(connected)ctx.lineTo(x(point[0]),y(point[1]));else ctx.moveTo(x(point[0]),y(point[1]));
        connected=true;
      }
      ctx.strokeStyle=colors[index%colors.length];ctx.lineWidth=2.3;
      ctx.setLineDash(s.dashed?[5,4]:[]);ctx.stroke();
      ctx.setLineDash([]);
    });
    ctx.fillStyle=style.color;ctx.fillText(xLabel,width/2,height-12);ctx.fillText(yLabel,55,17);
    canvas.nextElementSibling.innerHTML=series.map((s,index)=>`<span><i class="plot-key key-${index%5}"></i>${esc(s.name)}</span>`).join("");
    const details=document.createElement("details");
    details.innerHTML="<summary>Read numerical data</summary><pre></pre>";
    details.querySelector("pre").textContent=series.map(s=>s.name+"\n"+s.data.map(p=>p.join(", ")).join("\n")).join("\n\n");
    canvas.parentElement.querySelector("details")?.remove();
    canvas.parentElement.append(details);
  }
  function graph(id,title) {
    return `<section class="section"><h2>${title}</h2><canvas id="${id}" class="plot" role="img" aria-label="${title}"></canvas><div class="plot-legend"></div></section>`;
  }
  const series=(name,values,step=1,component=null)=>({name,data:values.map((v,i)=>[i*step,component===null?v:v[component]])});
  function draw(){
    if(!result || !main.querySelector("#simulation-results")) return;
    colors=document.documentElement.dataset.theme==="dark"?["#9cdbb2","#ffb98e","#99bbff","#d6bcfa","#8ddade"]:["#216b50","#b44f20","#3f68b0","#8767a8","#297b80"];
    const output=main.querySelector("#simulation-results");
    if(kind==="modeling") {
      output.innerHTML=`<p class="panel">Euler model · ${result.euler_stable?"asymptotically stable":"outside the strict asymptotic stability condition"}<br>Euler eigenvalues · ${result.euler_eigenvalues.map(([r,i])=>r.toFixed(4)+(i?" + "+i.toFixed(4)+"i":"")).join(", ")}</p>
      ${result.zoh[0].map((_,i)=>graph("model-state-"+i,"State "+(i+1))).join("")}
      <details><summary>Discrete model matrices</summary><pre>${esc(JSON.stringify({Euler_A:result.euler_A,ZOH_A:result.zoh_A,ZOH_B:result.zoh_B},null,2))}</pre></details>`;
      result.zoh[0].forEach((_,i)=>plot("model-state-"+i,[series("Continuous",result.continuous,result.h/10,i),{...series("Euler",result.euler,result.h,i),dashed:true},series("ZOH",result.zoh,result.h,i)],"Time","State "+(i+1)));
    } else if(kind==="lqr") {
      output.innerHTML=`<p class="panel">Optimal cost · ${result.cost.toPrecision(6)}<br>Riccati value x₀ᵀP₀x₀ · ${result.value_cost.toPrecision(6)}<br>Squared control effort Σu² · ${result.effort.toPrecision(6)}</p>
      ${graph("lqr-states","State trajectories")}${graph("lqr-controls","Input trajectory")}
      <details><summary>Riccati matrices and gains</summary><pre>${esc(JSON.stringify({P:result.P,gains:result.gains},null,2))}</pre></details>`;
      plot("lqr-states",result.x[0].map((_,i)=>series("State "+(i+1),result.x,1,i)));
      plot("lqr-controls",[series("Control",result.u)]);
    } else if(kind==="dp" || kind==="mpc") {
      output.innerHTML=`<p class="panel">${result.feasible?"All simulated states admit a grid-feasible plan.":"The current state has no grid-feasible plan under these settings."}</p>
      ${graph("grid-states",kind==="dp"?"Optimal first prediction":"Measured and predicted states")}
      ${kind==="mpc"?graph("grid-inputs","Applied controls"):""}
      ${graph("grid-values","Cost-to-go functions")}
      <details><summary>Optimized predictions at each step</summary><pre>${esc(JSON.stringify(result.predictions,null,2))}</pre></details>`;
      const first=result.predictions[0];
      plot("grid-states",kind==="dp" ? first?[series("Predicted state",first.x)]:[] :
        [series("Measured state",result.x),...result.predictions.slice(0,4).map((p,i)=>({name:"Prediction at "+i,data:p.x.map((v,k)=>[i+k,v]),dashed:true}))]);
      if(kind==="mpc")plot("grid-inputs",[series("Applied input",result.u)]);
      const stages=[0,Math.floor(result.horizon/2),result.horizon].filter((n,i,array)=>array.indexOf(n)===i);
      plot("grid-values",stages.map(k=>({name:"V at stage "+k,data:result.states.map((x,i)=>[x,result.values[k][i]])})),"State","Optimal value");
    } else if(kind==="sets"){
      output.innerHTML=graph("sets-reachable","Forward reachable interval")+graph("sets-controllable","Backward controllable interval")+graph("sets-invariant","Invariant-set iteration");
      for(const key of ["reachable","controllable","invariant"]){
        plot("sets-"+key,[{name:"Lower endpoint",data:result[key].map((set,i)=>[i,set?set[0]:null])},{name:"Upper endpoint",data:result[key].map((set,i)=>[i,set?set[1]:null])}],"Iteration","State");
      }
      if(result.invariant.at(-1)===null)output.insertAdjacentHTML("afterbegin",'<p class="panel">The invariant-set iteration became empty under these disturbance and input bounds.</p>');
    } else {
      output.innerHTML=`<p class="panel">${result.feasible?`Optimal vertex (${result.optimum.map(x=>x.toFixed(3)).join(", ")}) · Objective ${result.value.toFixed(3)}<br>Active constraints · ${result.active.map(esc).join(", ")}`:"The feasible set is empty."}</p>
      ${graph("lp-region","Feasible region and objective level sets")}`;
      const canvas=main.querySelector("#lp-region");
      const {ctx,width,height,style}=context(canvas);
      const scale=Math.min(width-90,height-70)/5;
      const point=(x,y)=>[width/2+x*scale,height/2-y*scale];
      ctx.strokeStyle=style.getPropertyValue("--line");
      for(let i=-2;i<=2;i++){
        ctx.beginPath();ctx.moveTo(...point(i,-2.5));ctx.lineTo(...point(i,2.5));ctx.stroke();
        ctx.beginPath();ctx.moveTo(...point(-2.5,i));ctx.lineTo(...point(2.5,i));ctx.stroke();
        ctx.fillStyle=style.color;ctx.fillText(String(i),...point(i,-2.4));
      }
      if(result.feasible){
        ctx.beginPath();
        result.vertices.forEach((p,i)=>i?ctx.lineTo(...point(...p)):ctx.moveTo(...point(...p)));
        ctx.closePath();ctx.fillStyle=style.getPropertyValue("--highlight");ctx.fill();ctx.strokeStyle=style.getPropertyValue("--accent");ctx.stroke();
        const c=JSON.parse(form.querySelector("#objective").value);
        for(const offset of [0,.5,1,2]){
          const level=result.value+offset;
          ctx.beginPath();ctx.setLineDash([4,3]);ctx.strokeStyle=colors[1];
          if(Math.abs(c[1])>1e-10){ctx.moveTo(...point(-3,(level+3*c[0])/c[1]));ctx.lineTo(...point(3,(level-3*c[0])/c[1]));}
          else if(Math.abs(c[0])>1e-10){ctx.moveTo(...point(level/c[0],-3));ctx.lineTo(...point(level/c[0],3));}
          ctx.stroke();ctx.setLineDash([]);
        }
        ctx.fillStyle=colors[2];ctx.beginPath();ctx.arc(...point(...result.optimum),5,0,2*Math.PI);ctx.fill();
      }
      ctx.fillStyle=style.color;ctx.fillText("x₁",width-30,height/2);ctx.fillText("x₂",width/2,20);
      canvas.nextElementSibling.textContent="Filled region · feasible set. Dashed lines · objective level sets. Point · one optimal vertex.";
    }
  }
  async function run(){
    if(running) return;
    running=true;
    const status=main.querySelector("#simulation-status");
    const button=form.querySelector("button");
    button.disabled=true;status.textContent="Computing…";
    try{
      const data={kind};
      form.querySelectorAll("input").forEach(input=>{
        data[input.id]=["A","B","Q","P","x0","objective"].includes(input.id) && input.type!=="number" ? JSON.parse(input.value) : Number(input.value);
      });
      if(kind==="dp"||kind==="mpc"){data.terminal_zero=form.querySelector("#terminal").value==="zero";data.disturbance??=0;}
      result=await request("/api/simulate",data);
      if(!form.isConnected) return;
      draw();status.textContent="Computed from the stated model.";
    }catch(error){if(form.isConnected)status.textContent=error.message;}
    finally{running=false;button.disabled=false;}
  }
  form.addEventListener("submit",event=>{event.preventDefault();run();});
  const observer=new ResizeObserver(()=>{if(form.isConnected&&result)draw();else if(!form.isConnected)observer.disconnect();});
  observer.observe(main);
  function redrawTheme(){
    if(form.isConnected)draw();
    else{observer.disconnect();window.removeEventListener("controls-theme-change",redrawTheme);}
  }
  window.addEventListener("controls-theme-change",redrawTheme);
  await run();
}
