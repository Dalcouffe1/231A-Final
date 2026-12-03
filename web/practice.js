import {mathHTML, stepsHTML} from "/math.js";
export function practicePages({main,request,esc,getState,refresh}) {
  let requestId=0;
  const moduleNames=["Modeling","Optimization","Optimal Control","Receding Horizon Control"];
  async function render(template) {
    const current=++requestId;
    main.innerHTML='<p role="status">Loading practice…</p>';
    if(template){
      const problem=await request("/api/practice/problem?id="+encodeURIComponent(template));
      if(current!==requestId || location.hash!=="#practice/"+template) return;
      return showProblem(problem);
    }
    const data=await request("/api/practice");
    if(current!==requestId || location.hash!=="#practice") return;
    const state=getState();
    main.innerHTML=`<h1>Practice Bank</h1><p class="muted">Original exam problems and analytically checked generated practice.</p>
      <div class="form-pair"><div><label for="practice-origin">Question origin</label><select id="practice-origin"><option value="all">All origins</option><option value="generated">Generated practice</option><option value="variation">Midterm variations</option><option value="original">Original midterm</option></select></div>
      <div><label for="practice-module">Module</label><select id="practice-module"><option value="">All modules</option>${moduleNames.map((name,i)=>`<option value="${i}">${name}</option>`).join("")}</select></div>
      <div><label for="practice-difficulty">Difficulty</label><select id="practice-difficulty"><option value="">All levels</option><option>Foundation</option><option>Exam core</option><option>Advanced</option></select></div>
      <div><label for="practice-status">History</label><select id="practice-status"><option value="all">All problems</option><option value="missed">Previously missed</option><option value="new">Not attempted</option></select></div></div>
      <section class="section" id="practice-list"></section><section class="section"><h2>Generated-practice history</h2>
      ${data.attempts.filter(a=>!a.template.startsWith("hw:")).reverse().map(a=>`<details><summary>${esc(data.templates.find(t=>t.id===a.template)?.title||a.template)} · ${a.day} · ${a.result}</summary>
      <p class="submitted-answer">${esc(a.answer)}</p><button class="secondary" data-review-attempt="${a.id}">Review explanation</button><div id="practice-review-${a.id}"></div></details>`).join("")||"<p>Submit a generated problem to begin tracking practice.</p>"}</section>`;
    function list(){
      const origin=main.querySelector("#practice-origin").value;
      const module=main.querySelector("#practice-module").value;
      const difficulty=main.querySelector("#practice-difficulty").value;
      const status=main.querySelector("#practice-status").value;
      const bank=data.templates.map(t=>{
        const topic=state.topics.find(topic=>topic.id===t.topic);
        return {...t,module:topic.module,origin:t.origin||"generated",href:"#practice/"+t.id,history:data.attempts.filter(a=>a.template===t.id)};
      }).concat(state.questions.map(q=>{
        const topic=state.topics.find(t=>t.questions.includes(q.id));
        return {id:q.id,title:"Question "+q.id+" · "+q.title,module:topic?.module??0,difficulty:"Exam core",origin:"original",href:"#q/"+q.id,history:q.history};
      }));
      const matches=bank.filter(t=>(origin==="all"||origin===t.origin)&&(module===""||Number(module)===t.module)&&(!difficulty||difficulty===t.difficulty)
        &&(status!=="missed"||t.history.some(a=>["partial","incorrect"].includes(a.result)))&&(status!=="new"||!t.history.length));
      const row=t=>`<a class="lesson-row" href="${t.href}"><div><strong>${esc(t.title)}</strong><small>${t.origin==="original"?"Original course question":t.origin==="variation"?"Verified midterm variation":"Generated practice"} · ${t.difficulty}</small></div>
      <span class="status">${t.history.length?t.history.length+" attempts":"Start"}</span></a>`;
      const modules=[...new Set(matches.map(t=>t.module))].sort();
      main.querySelector("#practice-list").innerHTML=modules.map(m=>{
        const group=matches.filter(t=>t.module===m);
        return `<details class="group-list" ${modules.length===1?"open":""}><summary><strong>${moduleNames[m]}</strong> <span class="muted">${group.length} problems · ${group.filter(t=>t.history.length).length} attempted</span></summary>${group.map(row).join("")}</details>`;
      }).join("")||"<p>No problems match these filters.</p>";
    }
    main.querySelectorAll("select").forEach(select=>select.addEventListener("change",list));
    list();
    main.querySelectorAll("[data-review-attempt]").forEach(button=>button.addEventListener("click",async()=>{
      const id=Number(button.dataset.reviewAttempt);
      const target=main.querySelector("#practice-review-"+id);
      try{
        const result=await request("/api/practice/review?id="+id);
        target.innerHTML=feedback(result.problem,result.attempt.result,result.attempt.id);
        attachAssessment(target);
      }catch(error){target.textContent=error.message;}
    }));
  }
  function feedback(problem,result,id){
    return `<section class="panel"><h2>${result==="correct"?"Correct":result==="incorrect"?"Review the method":"Review your reasoning"}</h2><p>${mathHTML(problem.explanation)}</p>${stepsHTML(problem.steps,"Worked solution")}
      ${problem.rubric?.length?`<p class="muted">Use this rubric to assess your proof. Automated proof grading is unavailable.</p><ul>${problem.rubric.map(item=>`<li>${esc(item)}</li>`).join("")}</ul>
      ${result==="ungraded"?`<form data-assess="${id}"><label for="proof-score-${id}">Rubric assessment</label><select id="proof-score-${id}"><option value="correct">Correct</option><option value="partial">Partially correct</option><option value="incorrect">Incorrect</option></select><div class="bar"><button>Save rubric assessment</button></div><p role="status"></p></form>`:""}`:""}
      <p><a href="#practice/${problem.id}">Try the next variation</a> · <a href="#lesson/${problem.topic}">Review the lesson</a></p></section>`;
  }
  function attachAssessment(target){
    target.querySelectorAll('a[href^="#practice/"]').forEach(link=>link.addEventListener("click",event=>{
      if(link.hash===location.hash){event.preventDefault();render(link.hash.split("/")[1]);}
    }));
    target.querySelector("[data-assess]")?.addEventListener("submit",async event=>{
      event.preventDefault();
      const form=event.currentTarget;
      const button=form.querySelector("button");button.disabled=true;
      try{
        await request("/api/practice/assess",{id:Number(form.dataset.assess),result:form.querySelector("select").value});
        await refresh(false);
        form.querySelector('[role="status"]').textContent="Rubric assessment saved.";
      }catch(error){form.querySelector('[role="status"]').textContent=error.message;button.disabled=false;}
    });
  }
  function showProblem(problem){
    main.innerHTML=`<p><a href="#practice">Practice Bank</a></p><h1>${esc(problem.title)}</h1><p class="muted">${problem.origin==="variation"?`Verified variation of original midterm Question ${problem.question} · <a href="#q/${problem.question}">open the original</a>`:"Generated practice"} · ${problem.difficulty}</p>
      <p class="section problem-prompt">${mathHTML(problem.prompt)}</p><form id="practice-answer">
      ${problem.type==="choice"?`<fieldset><legend>Your answer</legend>${problem.choices.map((choice,i)=>`<label class="check"><input type="radio" name="choice" value="${i}" required> ${mathHTML(choice)}</label><br>`).join("")}</fieldset>`:
      `<label for="generated-answer">Your answer</label><p class="muted" id="answer-format">${problem.type==="number"?"Enter a decimal or fraction, e.g. 2.5 or -5/2.":problem.type==="matrix"?"Enter a JSON array, e.g. [1, -2] or [[0,0],[4,8]].":"Write your argument; you will assess it against the rubric."}</p><textarea id="generated-answer" aria-describedby="answer-format" maxlength="20000" required></textarea>`}
      <div class="bar"><button>Submit for review</button></div><p id="practice-error" role="status"></p></form><div id="practice-feedback"></div>`;
    main.querySelector("#practice-answer").addEventListener("submit",async event=>{
      event.preventDefault();
      const form=event.currentTarget;
      const button=form.querySelector("button");button.disabled=true;
      try{
        const answer=problem.type==="choice"?form.querySelector('[name="choice"]:checked').value:form.querySelector("textarea").value;
        const result=await request("/api/practice/grade",{template:problem.id,variant:problem.variant,answer});
        await refresh(false);
        const target=main.querySelector("#practice-feedback");
        target.innerHTML=feedback({...problem,explanation:result.explanation,rubric:result.rubric,steps:result.steps},
          result.correct===null?"ungraded":result.correct?"correct":"incorrect",result.id);
        attachAssessment(target);
        form.querySelectorAll("textarea,input").forEach(input=>input.disabled=true);
        button.textContent="Attempt saved";
        target.scrollIntoView({behavior:"instant",block:"start"});
      }catch(error){form.querySelector("#practice-error").textContent=error.message;button.disabled=false;}
    });
  }
  return {render};
}
