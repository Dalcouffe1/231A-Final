const main=document.querySelector("#content");
const escape=value=>String(value??"").replace(/[&<>"']/g,char=>({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"}[char]));
const moduleNames=["Modeling","Optimization","Optimal Control","Receding Horizon Control"];
const directions={
  a:{name:"Guided study",summary:"A clear next step, then a manageable study queue.",best:"Daily study and building a consistent practice routine.",risk:"Less of the full curriculum is visible on the first screen.",inspiration:"Anki, Duolingo, StudyFetch and course-path interfaces."},
  b:{name:"Focus desk",summary:"The original problem, your working and source material together.",best:"Long derivations and deliberate exam practice.",risk:"The workspace is denser and asks you to choose a task earlier.",inspiration:"OpenStax, Stanford, CS50, Exercism and Desmos."},
  c:{name:"Course atlas",summary:"See the course structure and choose a concept in context.",best:"Finding gaps and connecting modeling, optimization and control.",risk:"The map needs a focused single-module view on smaller screens.",inspiration:"Seeing Theory, Mathigon, Khan Academy and The Odin Project."}
};
const iconPaths={
  home:'<path d="M3 10 12 3l9 7v10H3z"/><path d="M9 20v-7h6v7"/>',
  learn:'<path d="M3 4h6a3 3 0 0 1 3 3v14a4 4 0 0 0-4-3H3zM21 4h-6a3 3 0 0 0-3 3v14a4 4 0 0 1 4-3h5z"/>',
  practice:'<path d="m15 5 4 4M4 20l4-1L21 6l-4-4L4 15z"/>',
  library:'<path d="M4 4v16M9 4v16M14 4v16M18 4l3 16"/>',
  exam:'<rect x="5" y="4" width="14" height="17" rx="2"/><path d="M9 4V2h6v2M9 10h6M9 14h6M9 18h3"/>',
  search:'<circle cx="10" cy="10" r="6"/><path d="m15 15 5 5"/>',
  arrow:'<path d="M4 12h15M13 6l6 6-6 6"/>',
  chevron:'<path d="m9 5 7 7-7 7"/>',
  clock:'<circle cx="12" cy="12" r="9"/><path d="M12 6v6l4 2"/>',
  nodes:'<circle cx="5" cy="5" r="2"/><circle cx="19" cy="5" r="2"/><circle cx="12" cy="19" r="2"/><path d="M7 5h10M6 7l5 10M18 7l-5 10"/>'
};
const icon=name=>`<svg class="icon" viewBox="0 0 24 24" aria-hidden="true">${iconPaths[name]||iconPaths.learn}</svg>`;
let course;
let references=[];
let selectedQuestion=1;
const questionByVersion={a:1,b:1,c:1};
let selectedTopic="euler";
let selectedModule=0;
let studyMode="independent";
let hintCount=0;
let previewAnswer="";
let previewFeedback="";
let focusedTab="theory";

function mathNodes(){
  main.querySelectorAll("[data-math]").forEach(node=>{
    if(window.katex)window.katex.render(node.dataset.math,node,{displayMode:true,throwOnError:false,trust:false});
    else node.textContent=node.dataset.math;
  });
}
function formula(value,className="formula-preview"){
  return `<div class="${className}" data-math="${escape(value)}"></div>`;
}
const matrixFormula=String.raw`A_c=\begin{bmatrix}-0.1&0\\4&-0.5\end{bmatrix}`;
const eulerFormula=String.raw`A_d=I+T_s A_c`;
const eigenFormula=String.raw`\lambda_1=1-0.1T_s,\quad\lambda_2=1-0.5T_s`;
function daysUntil(){
  return Math.max(0,Math.round((Date.parse("2026-12-16")-Date.parse(course.today))/86400000));
}
function mastered(){
  return course.questions.filter(question=>question.mastered).length;
}
function reviewed(){
  return course.topics.filter(topic=>topic.completed).length;
}
function activeModeLink(version,view,name,iconName){
  const current=(location.hash.split("/")[1]||"overview")===view;
  return `<a href="#${version}/${view}" ${current?'aria-current="page"':""}>${icon(iconName)}<span>${name}</span></a>`;
}
function aShell(body,view){
  return `<div class="version-a"><aside class="a-side"><div class="a-brand"><span class="brand-mark">A</span><span>Advanced Controls</span></div>
    <nav aria-label="Guided study navigation">${activeModeLink("a","overview","Today","home")}${activeModeLink("a","curriculum","Learn","learn")}${activeModeLink("a","practice","Practice","practice")}<a href="#research">${icon("library")}<span>Resources</span></a><a href="http://127.0.0.1:18765/#exams" target="_blank" rel="noopener">${icon("exam")}<span>Exam prep</span></a></nav>
    <div class="side-course"><strong>UC Berkeley</strong>ME C231A / EE C220B<br>Experiential Advanced Control I</div></aside>
    <div class="a-content"><div class="a-toolbar"><span>Fall 2026 · Your study workspace</span><a class="search-button" href="#a/curriculum">${icon("search")}Find a topic</a></div>${body}</div></div>`;
}
function gallery(){
  document.title="Advanced Controls · Choose a design direction";
  main.innerHTML=`<div class="gallery"><h1>Three ways to make this your study space.</h1>
    <p class="intro">Each direction uses the same controls course. Open a preview, explore its curriculum and try the problem workspace. Your choice will set the direction for the next build.</p>
    <div class="gallery-grid">${Object.entries(directions).map(([id,d],index)=>`<article class="direction">
    <a class="direction-image" href="#${id}/overview" aria-label="Open ${d.name} preview"><img src="/previews/${id}.png" alt="${d.name} interface preview"></a>
    <div class="direction-body"><h2>${index+1}. ${d.name}</h2><p>${d.summary}</p>
    <ul>${id==="a"?"<li>One recommended next action</li><li>Grouped navigation and a study queue</li><li>Compact, expandable curriculum</li>":id==="b"?"<li>Problem and working space side by side</li><li>Local question navigation</li><li>Source and hint tools in context</li>":"<li>Four connected course modules</li><li>Topic context beside the map</li><li>Visual distinctions between subjects</li>"}</ul>
    <a class="primary" href="#${id}/overview">Explore version ${index+1} ${icon("arrow")}</a><small>Best fit · ${d.best}<br>Tradeoff · ${d.risk}</small></div></article>`).join("")}</div>
    <div class="comparison-table"><h2>How the directions compare</h2><table><thead><tr><th>Study need</th><th>Current interface</th><th>Guided study</th><th>Focus desk</th><th>Course atlas</th></tr></thead>
    <tbody><tr><td>Starting a session</td><td>Choose among eleven destinations</td><td>Follow the next task</td><td>Open a problem workspace</td><td>Select a concept on the map</td></tr>
    <tr><td>Course navigation</td><td>Long module list</td><td>Expandable groups</td><td>Local outline</td><td>Module lanes and topic context</td></tr>
    <tr><td>Mathematical work</td><td>Prompt above answer</td><td>Staged study sequence</td><td>Prompt beside draft</td><td>Concept beside the work area</td></tr>
    <tr><td>Primary emphasis</td><td>Access to every feature</td><td>What to do next</td><td>The active problem</td><td>How topics connect</td></tr></tbody></table></div>
    <div class="gallery-foot"><a href="#research">Read the 50-site comparison</a><a href="http://127.0.0.1:18765/" target="_blank" rel="noopener">Open the current app</a><span>Preview interactions are local. Study records are read-only.</span></div></div>`;
}
function aOverview(){
  return aShell(`<div class="a-heading"><div><h1>Your next study session</h1><p>Start with one original problem. Build from there.</p></div><div class="exam-label">Final exam<strong>December 16 · ${daysUntil()} days</strong></div></div>
    <div class="a-columns"><section class="next-task"><div class="next-top"><span>Recommended next</span><span class="pill">Original midterm</span></div>
    <div class="next-body"><h2>Euler discretization<br>and stability</h2><p>Find the sampling times that preserve asymptotic stability. Work independently before revealing the solution.</p>
    ${formula(eulerFormula)}<div class="button-row"><a class="primary" href="#a/practice">Start independent attempt ${icon("arrow")}</a><button class="text-button" data-guided>Use guided mode</button></div></div>
    <div class="next-foot"><span>Question 1 · 6 points</span><span>Source · Fall 2026 midterm, page 2</span></div></section>
    <aside class="plan-panel"><h2>A suggested study queue</h2><p>Move from recall to a deeper derivation.</p><ol class="study-queue"><li><strong>Euler stability</strong><small>Original question · Independent work</small></li><li><strong>Convexity and KKT</strong><small>Revisit assumptions and conditions</small></li><li><strong>Riccati recursion</strong><small>Derive the feedback gain</small></li></ol><a class="outline" href="http://127.0.0.1:18765/#planner" target="_blank" rel="noopener">View your full study plan</a></aside></div>
    <section class="a-section"><div class="section-heading"><h2>Your course progress</h2><a href="#a/curriculum">Browse curriculum</a></div><div class="progress-strip">
    <div><p>Original midterm mastery<strong>${mastered()} / 10</strong></p><div class="progress-track"></div></div><div><p>Lessons reviewed<strong>${reviewed()} / ${course.topics.length}</strong></p><div class="progress-track"></div></div></div></section>
    <section class="a-section"><div class="section-heading"><h2>Continue through the course</h2><a href="#a/curriculum">All topics ${icon("arrow")}</a></div><div class="module-list">${moduleNames.map((name,index)=>`<a class="module-row" href="#a/curriculum"><span class="module-glyph">${["A","B","C","D"][index]}</span><span><strong>${name}</strong><small>${course.topics.filter(t=>t.module===index).length} topics · ${course.topics.filter(t=>t.module===index&&t.completed).length} reviewed</small></span><span class="chevron">${icon("chevron")}</span></a>`).join("")}</div></section>`,"overview");
}
function curriculumGroups(version){
  return moduleNames.map((name,index)=>`<details class="module-details" ${index===0?"open":""}><summary>${name}<small>${course.topics.filter(t=>t.module===index).length} topics</small></summary>
    ${course.topics.filter(t=>t.module===index).map(topic=>`<a class="topic-link" href="#${version}/lesson/${topic.id}"><span>${escape(topic.title)}</span><small>${topic.awaiting?"Awaiting review":topic.completed?"Reviewed":"Open lesson"}</small></a>`).join("")}</details>`).join("");
}
function aCurriculum(){
  return aShell(`<div class="a-heading"><div><h1>Learn the course</h1><p>${reviewed()} of ${course.topics.length} lesson reviews completed</p></div></div>${curriculumGroups("a")}`,"curriculum");
}
function lessonContent(){
  if(focusedTab==="example")return `<h2>Find the admissible sampling times</h2><p>The diagonal entries of a triangular matrix are its eigenvalues. For the original midterm model, Euler therefore gives the two eigenvalues below.</p>${formula(eigenFormula)}<h3>Intersect both bounds</h3><p>The first mode requires 0 &lt; Tₛ &lt; 20. The second requires 0 &lt; Tₛ &lt; 4. Both must hold, so the stable interval is 0 &lt; Tₛ &lt; 4.</p>`;
  if(focusedTab==="practice")return `<h2>Try the original problem</h2><p>Write the discrete transition matrix, find both eigenvalues and enforce the strict unit-disk condition.</p>${formula(matrixFormula)}<div class="button-row"><a class="primary" href="#a/practice">Open independent practice ${icon("arrow")}</a></div>`;
  return `<h2>Why sampling time changes stability</h2><p>Euler advances the state along its current slope. A large step can overshoot repeatedly, even when the underlying continuous system decays.</p>${formula(eulerFormula)}<h3>From continuous modes to discrete modes</h3><p>For a continuous-time eigenvalue λ, forward Euler produces the discrete eigenvalue 1 + Tₛλ. Every discrete mode must lie strictly inside the unit disk.</p>${formula(String.raw`|1+T_s\lambda_i(A_c)|<1\quad\text{for every }i`)}<h3>Watch the boundary</h3><p>The endpoints are excluded. An eigenvalue on the unit circle does not meet the strict asymptotic stability condition.</p>`;
}
function aLesson(topicId){
  const topic=course.topics.find(t=>t.id===topicId)||course.topics.find(t=>t.id==="euler");
  const isEuler=topic.id==="euler";
  return aShell(`<div class="a-heading"><div><p class="eyeless-meta">${moduleNames[topic.module]} / Lesson</p><h1>${escape(topic.title)}</h1><p>Understand the method. Then test it on the original problem.</p></div></div>
    <div class="section-tablist" aria-label="Lesson stages">${[["theory","Understand"],["example","Worked example"],["practice","Try it"]].map(([id,name])=>`<button data-lesson-tab="${id}" aria-pressed="${focusedTab===id}">${name}</button>`).join("")}</div>
    <div class="reader-layout"><article class="lesson-sheet">${isEuler?lessonContent():`<h2>${escape(topic.title)}</h2><p>This preview demonstrates the reading layout. The complete lesson is available in your current study app.</p><div class="button-row"><a class="primary" href="http://127.0.0.1:18765/#lesson/${topic.id}" target="_blank" rel="noopener">Open current lesson</a></div>`}</article>
    <aside class="plan-panel"><h2>In this lesson</h2><ul class="topic-outline"><li>Intuition</li><li>Mathematical formulation</li><li>Assumptions and conditions</li><li>Worked example</li><li>Independent attempt</li></ul><p class="preview-state">${isEuler?"Original reference · Fall 2026 midterm, page 2.":"Course-specific source references stay beside the lesson."} The explanation is an authored study aid.</p></aside></div>`,"curriculum");
}
function questionBody(question){
  if(question.id!==1)return `<div class="question-images">${Array.from({length:question.prompts},(_,i)=>`<img src="/prompt/${question.id}-${i+1}.webp" alt="Original midterm question ${question.id}, excerpt ${i+1}">`).join("")}</div>`;
  return `<p>Consider the stable, continuous-time system</p>${formula(String.raw`\dot x(t)=\begin{bmatrix}-0.1&0\\4&-0.5\end{bmatrix}x(t).`)}<p class="problem-question">For which range of sampling times Tₛ &gt; 0 is the Euler discretization of this system stable?</p>`;
}
function draft(){
  return `<section class="draft-area"><h2>Your working</h2><p>Write the derivation before checking the solution.</p><label for="answer-draft">Answer and reasoning</label><textarea id="answer-draft" placeholder="Start with A_d = I + TₛA_c…">${escape(previewAnswer)}</textarea>
    <div class="button-row"><button class="outline" data-hint>Reveal a hint</button><button class="primary" data-review>Review my attempt ${icon("arrow")}</button></div>
    <div id="hint-output">${hintContent()}</div><div id="feedback-output">${feedbackContent()}</div><div class="scratch-heading"><strong>Keep the full method in view</strong>Transition matrix → eigenvalues → stability bounds → intersection.</div><p class="preview-state">Design preview. This draft stays in the preview and is not added to your study history.</p></section>`;
}
function hintContent(){
  if(!hintCount)return "";
  const hints=selectedQuestion===1?["Form the Euler matrix A_d = I + TₛA_c.","A triangular matrix has its eigenvalues on the diagonal. Enforce |λ| < 1 on both."]:
    ["Begin with the model and assumptions in the original prompt.","Write the relevant definition or optimality condition before simplifying the algebra."];
  return hints.slice(0,hintCount).map(text=>`<p class="work-hint">${text}</p>`).join("");
}
function feedbackContent(){
  return previewFeedback?`<div class="feedback">${previewFeedback}</div>`:"";
}
function problemPaper(){
  const question=course.questions[selectedQuestion-1];
  return `<article class="paper"><div class="paper-meta"><span>Original Fall 2026 midterm</span><span>${question.points} points</span></div><h2>Question ${question.id}</h2>${questionBody(question)}<div class="source-note">Verified original source · Page ${question.pages.join(", ")}<br>The official solution is available after your independent attempt.</div></article>`;
}
function aPractice(){
  const question=course.questions[selectedQuestion-1];
  return aShell(`<div class="a-heading"><div><p class="eyeless-meta">Midterm Mastery / Question ${question.id}</p><h1>${escape(question.title)}</h1><p>Original problem · ${question.points} points</p></div></div>
    <div class="section-tablist" aria-label="Practice modes"><button data-mode="independent" aria-pressed="${studyMode==="independent"}">Independent attempt</button><button data-mode="guided" aria-pressed="${studyMode==="guided"}">Guided practice</button></div>
    <div class="b-desk">${problemPaper()}${draft()}</div>`,"practice");
}
function bShell(body,view="overview"){
  return `<div class="version-b"><header class="b-top"><div class="b-brand">Advanced Controls<small>UC Berkeley · ME C231A / EE C220B</small></div><nav aria-label="Focus desk navigation"><a href="#b/curriculum" ${view==="curriculum"?'aria-current="page"':""}>Course</a><a href="#b/overview" ${view!=="curriculum"?'aria-current="page"':""}>Practice</a><a href="#research">Reference library</a></nav><span class="exam-tag">Final · Dec 16 · ${daysUntil()} days</span></header>
    <div class="b-layout"><aside class="b-outline"><h2>Original midterm <span>10 questions</span></h2><nav aria-label="Original questions">${course.questions.map(q=>`<a href="#b/practice/${q.id}" class="${q.id===selectedQuestion?"active":""}"><span class="outline-index">${String(q.id).padStart(2,"0")}</span><span>${escape(q.title)}</span></a>`).join("")}</nav><div class="mini-source">The professor's announcement states that four identical questions will return. The four are unspecified.<a href="http://127.0.0.1:18765/#intelligence" target="_blank" rel="noopener">View exam information</a></div></aside><div class="b-main">${body}</div></div></div>`;
}
function bOverview(){
  const question=course.questions[selectedQuestion-1];
  return bShell(`<div class="b-location"><span>Midterm mastery / Original question</span><a href="#b/curriculum">Browse the course</a></div><div class="b-title"><div><h1>${escape(question.title)}</h1><p>Work through the original problem, with everything you need close by.</p></div><span class="pill">${question.points} points</span></div>
    <nav class="b-mode-bar" aria-label="Practice modes"><button data-mode="independent" aria-pressed="${studyMode==="independent"}">Independent attempt</button><button data-mode="guided" aria-pressed="${studyMode==="guided"}">Guided practice</button><button data-mode="learn" aria-pressed="${studyMode==="learn"}">Learn the solution</button></nav>
    <div class="b-desk">${problemPaper()}${studyMode==="learn"?`<section class="draft-area"><h2>The solution, step by step</h2>${selectedQuestion===1?`<p>For Question 1, the Euler matrix is triangular, with eigenvalues given below.</p>${formula(eigenFormula)}<p>Intersect 0 &lt; Tₛ &lt; 20 with 0 &lt; Tₛ &lt; 4. The strict stability interval is 0 &lt; Tₛ &lt; 4.</p>`:`<p>The complete official solution for this original question is available in your current app.</p><p><a href="http://127.0.0.1:18765/solution/${selectedQuestion}" target="_blank" rel="noopener">Open the official solution</a></p>`}<div class="button-row"><button class="primary" data-mode="independent">Try it independently</button></div></section>`:draft()}</div>`);
}
function bCurriculum(){
  return bShell(`<div class="b-location"><span>Course / Full curriculum</span><span>${course.topics.length} topics</span></div><div class="b-title"><div><h1>Your control theory reference desk</h1><p>Find a topic, read its source and move straight into practice.</p></div></div><div class="a-section">${curriculumGroups("b")}</div>`,"curriculum");
}
function bLesson(topicId){
  const topic=course.topics.find(t=>t.id===topicId)||course.topics[0];
  return bShell(`<div class="b-location"><a href="#b/curriculum">Course curriculum</a><span>${moduleNames[topic.module]}</span></div><div class="b-title"><h1>${escape(topic.title)}</h1></div><article class="paper a-section">${topic.id==="euler"?lessonContent():`<p>This preview demonstrates the reading workspace. Open the complete lesson for the full course explanation.</p><div class="button-row"><a class="primary" href="http://127.0.0.1:18765/#lesson/${topic.id}" target="_blank" rel="noopener">Open current lesson</a></div>`}</article>`,"curriculum");
}
function cShell(body,view="overview"){
  return `<div class="version-c"><header class="c-top"><div class="c-brand">${icon("nodes")}Advanced Controls</div><nav aria-label="Course atlas navigation"><a href="#c/overview" ${view==="overview"?'aria-current="page"':""}>Course map</a><a href="#c/practice" ${view==="practice"?'aria-current="page"':""}>Practice</a><a href="#research">Sources</a></nav><span class="exam-tag">December 16 · ${daysUntil()} days to go</span></header><div class="c-workspace">${body}</div></div>`;
}
function cOverview(){
  const topic=course.topics.find(t=>t.id===selectedTopic)||course.topics[0];
  const prerequisites=topic.prerequisites.map(id=>course.topics.find(t=>t.id===id)).filter(Boolean);
  const shortTitles={"state-space":"State-space models","equilibria":"Equilibrium points","euler":"Euler & stability","zoh":"Zero-order hold","stability":"Eigenvalue stability","programs":"Programs & feasibility","norms":"Norm reformulations","integer":"Mixed-integer models","convexity":"Convexity","kkt":"KKT conditions","duality":"Duality & sensitivity","cftoc":"CFTOC formulation","batch":"Batch formulations","dp":"Dynamic programming","lqr":"Riccati recursion","infinite-lqr":"Infinite-horizon LQR","feedback":"Open loop & feedback","mpc":"MPC algorithm","mpc-feasibility":"Feasibility & stability","tracking":"Steady-state tracking","reachability":"Reachability","invariance":"Invariant sets","robust":"Robust MPC","learning":"Learning MPC"};
  return cShell(`<div class="c-heading"><div><h1>See how the course connects.</h1><p>Choose a concept. Understand its prerequisites. Put it into practice.</p></div><div class="c-legend"><span><i class="legend-dot current"></i>Selected topic</span><span><i class="legend-dot"></i>Ready to explore</span></div></div>
    <label class="c-module-mobile">Course module<select id="map-module">${moduleNames.map((name,i)=>`<option value="${i}" ${selectedModule===i?"selected":""}>${name}</option>`).join("")}</select></label>
    <div class="c-body"><div class="atlas">${moduleNames.map((name,index)=>`<section class="module-lane ${selectedModule===index?"mobile-selected":""}"><div class="lane-head"><strong>${name==="Receding Horizon Control"?"Receding Horizon":name}</strong><small>${course.topics.filter(t=>t.module===index).length} topics · ${course.topics.filter(t=>t.module===index&&t.completed).length} reviewed</small></div><div class="lane-nodes">
    ${course.topics.filter(t=>t.module===index).map(t=>`<button class="atlas-node" data-topic="${t.id}" aria-current="${t.id===topic.id}"><span class="node-title">${shortTitles[t.id]||escape(t.title)}</span><span class="node-meta"><i class="node-marker"></i>${t.awaiting?"Course review pending":t.questions.length?"Midterm connection":"Course concept"}</span></button>`).join("")}
    </div></section>`).join("")}</div><aside class="context-pane"><div class="context-module">${moduleNames[topic.module]}</div><h2>${escape(topic.title)}</h2><p>${topic.id==="euler"?"Sampling changes the discrete modes. Connect the transition matrix to the unit-disk stability condition.":"Explore this topic through its source material, an explanation and an independent attempt."}</p>
    ${topic.awaiting?'<p class="work-hint">The course-specific lesson is awaiting further source review.</p>':formula(topic.id==="euler"?String.raw`|1+T_s\lambda_i|<1`:topic.id==="lqr"?String.raw`u_k=-K_kx_k`:topic.formula)}
    <a class="primary" href="#c/lesson/${topic.id}">Explore this concept ${icon("arrow")}</a><a class="outline" href="#c/practice/${topic.questions[0]||1}">${topic.questions.length?"Practice the original problem":"Open midterm practice"}</a><div class="context-details"><strong>${prerequisites.length?"Builds on":"Course context"}</strong>${prerequisites.length?prerequisites.map(t=>escape(t.title)).join(", ")+"<br>":""}${topic.source_count} matching source files<br>${topic.questions.length?"Related midterm questions · "+topic.questions.join(", "):"Connect definitions to a worked example."}</div></aside></div>
    <div class="c-foot"><span>${reviewed()} of ${course.topics.length} lesson reviews completed</span><span>Original midterm mastery · ${mastered()} / 10</span><span>Module lanes group topics. Prerequisites appear in the detail panel.</span></div>`);
}
function cPractice(){
  return cShell(`<div class="c-heading"><div><h1>From concept to independent work.</h1><p>${escape(course.questions[selectedQuestion-1].title)} → Original midterm question ${selectedQuestion}</p></div></div><div class="b-desk">${problemPaper()}${draft()}</div>`,"practice");
}
function cLesson(topicId){
  const topic=course.topics.find(t=>t.id===topicId)||course.topics[0];
  return cShell(`<div class="c-heading"><div><h1>${escape(topic.title)}</h1><p>${moduleNames[topic.module]} / Explore the concept</p></div></div><article class="lesson-sheet">${topic.id==="euler"?lessonContent():`<h2>Keep the topic in context</h2><p>The topic map shows where this concept sits in the course. The current app contains its detailed notes and source matches.</p><div class="button-row"><a class="primary" href="http://127.0.0.1:18765/#lesson/${topic.id}" target="_blank" rel="noopener">Read current lesson</a></div>`}</article>`);
}
function research(){
  main.innerHTML=`<div class="research-page"><h1>What 50 learning websites suggest.</h1><p class="intro">A review of public learning pages, course catalogs, problem indexes, product previews and official documentation. Access limitations are recorded for each source. Signed-in workflows were not tested.</p>
    <div class="research-patterns"><article><h2>Make the next action obvious</h2><p>Review queues, starting-point quizzes and ordered courses reduce the decisions needed to begin. Guided study puts that lesson at the center.</p></article><article><h2>Keep the work together</h2><p>Local outlines, course-specific resources and editor/canvas pairings reduce trips between separate pages. Focus desk prioritizes the active problem.</p></article><article><h2>Show relationships</h2><p>Chapter structures, topic threads and prerequisites give a course shape. Course atlas makes the module structure the main navigation.</p></article></div>
    <p>The current interface already preserves original questions, renders mathematics and exposes its source material. The proposed changes focus on navigation hierarchy, reading space and moving from explanation to practice.</p>
    <div class="research-controls"><label class="sr-only" for="site-search">Search the website comparison</label><input id="site-search" type="search" placeholder="Search the 50-site comparison…"></div><div id="research-list"></div></div>`;
  function list(query=""){
    const matches=references.filter(row=>[row.name,row.surface,row.observed,row.adaptation].join(" ").toLowerCase().includes(query.toLowerCase()));
    main.querySelector("#research-list").innerHTML=matches.map(row=>`<article class="research-item"><h2>${row.id}. <a href="${row.url}" target="_blank" rel="noopener">${escape(row.name)}</a></h2><p class="surface">${escape(row.surface)}</p><p><strong>Observed</strong> · ${escape(row.observed)}</p><p><strong>Apply here</strong> · ${escape(row.adaptation)}</p><p><strong>Current gap</strong> · ${escape(row.current_gap)}</p><small>${escape(row.access_note)}</small></article>`).join("")||"<p>No matching sites.</p>";
  }
  main.querySelector("#site-search").addEventListener("input",event=>list(event.target.value));list();
}
function attach(){
  main.querySelectorAll("[data-guided]").forEach(button=>button.addEventListener("click",()=>{studyMode="guided";hintCount=1;location.hash="#a/practice";}));
  main.querySelectorAll("[data-mode]").forEach(button=>button.addEventListener("click",()=>{studyMode=button.dataset.mode;if(studyMode==="guided")hintCount=Math.max(1,hintCount);route();}));
  main.querySelector("#answer-draft")?.addEventListener("input",event=>previewAnswer=event.target.value);
  main.querySelector("[data-hint]")?.addEventListener("click",()=>{hintCount=Math.min(2,hintCount+1);main.querySelector("#hint-output").innerHTML=hintContent();});
  main.querySelector("[data-review]")?.addEventListener("click",()=>{
    if(!previewAnswer.trim()){main.querySelector("#feedback-output").innerHTML='<p class="work-hint" role="status">Write your reasoning before reviewing the solution.</p>';return;}
    previewFeedback=selectedQuestion===1?"The expected interval is 0 < Tₛ < 4. Check both eigenvalue bounds and their strict endpoints. This preview does not grade or save the attempt.":"In the full app, your submitted answer would unlock the official solution and self-assessment rubric.";
    main.querySelector("#feedback-output").innerHTML=feedbackContent();
  });
  main.querySelectorAll("[data-topic]").forEach(button=>button.addEventListener("click",()=>{
    selectedTopic=button.dataset.topic;selectedModule=course.topics.find(t=>t.id===selectedTopic).module;
    route();
    if(innerWidth<=680)main.querySelector(".context-pane").scrollIntoView({block:"start"});
  }));
  main.querySelector("#map-module")?.addEventListener("change",event=>{selectedModule=Number(event.target.value);selectedTopic=course.topics.find(t=>t.module===selectedModule).id;route();});
  main.querySelectorAll("[data-lesson-tab]").forEach(button=>button.addEventListener("click",()=>{focusedTab=button.dataset.lessonTab;route();}));
}
function route(){
  const [version,view="overview",argument]=location.hash.slice(1).split("/");
  document.querySelectorAll(".comparison-bar nav a").forEach(link=>{
    const active=version==="research"?link.hash==="#research":link.hash.startsWith("#"+version+"/");
    if(active)link.setAttribute("aria-current","page");else link.removeAttribute("aria-current");
  });
  if(version==="research"){research();return;}
  if(!directions[version]){gallery();return;}
  selectedQuestion=questionByVersion[version];
  document.title=directions[version].name+" · Advanced Controls design preview";
  if(view==="practice"&&argument&&Number(argument)>=1&&Number(argument)<=10){
    selectedQuestion=Number(argument);
    questionByVersion[version]=selectedQuestion;
  }
  if(version==="a")main.innerHTML=view==="curriculum"?aCurriculum():view==="practice"?aPractice():view==="lesson"?aLesson(argument):aOverview();
  else if(version==="b")main.innerHTML=view==="curriculum"?bCurriculum():view==="lesson"?bLesson(argument):bOverview();
  else main.innerHTML=view==="practice"?cPractice():view==="lesson"?cLesson(argument):cOverview();
  mathNodes();attach();
}

Promise.all([fetch("/course").then(r=>{if(!r.ok)throw Error("Open the main study app to load the course previews.");return r.json();}),
  fetch("/research.json").then(r=>r.json())]).then(([data,rows])=>{
    course=data;references=rows;route();
    window.addEventListener("hashchange",()=>{route();window.scrollTo(0,0);});
}).catch(error=>{main.innerHTML=`<div class="gallery"><h1>Preview is temporarily unavailable</h1><p class="intro">${escape(error.message)}</p></div>`;});
