import {mathHTML, stepsHTML} from "/math.js";
export function preparationPages({main, request, esc, getState, refresh}) {
  let currentRequest = 0;
  let cleanup = () => {};
  function leave() {
    cleanup();
    cleanup = () => {};
    document.body.classList.remove("printing");
  }
  function mathText(node, text) {
    node.replaceChildren();
    // Only delimited math goes to KaTeX. All other input remains text.
    // A newline right after a heading or displayed equation would print as an empty line.
    let afterBlock = false;
    for (const part of text.split(/(\$\$[\s\S]*?\$\$|\$[^$\n]+\$)/g)) {
      if (part.startsWith("$") && part.endsWith("$") && window.katex) {
        const displayMode = part.startsWith("$$");
        const amount = displayMode ? 2 : 1;
        const span = document.createElement("span");
        window.katex.render(part.slice(amount,-amount),span,{displayMode,throwOnError:false,trust:false});
        node.append(span);
        afterBlock = displayMode;
      } else {
        // Lines starting with "## " become section headings on the printed sheet.
        for (let piece of part.split(/^(## .*)$/m)) {
          if (piece.startsWith("## ")) {
            const heading = document.createElement("strong");
            heading.className = "sheet-heading";
            heading.textContent = piece.slice(3);
            node.append(heading);
            afterBlock = true;
          } else if (piece) {
            if (afterBlock && piece.startsWith("\n")) piece = piece.slice(1);
            afterBlock = false;
            if (piece) node.append(document.createTextNode(piece));
          }
        }
      }
    }
  }
  async function exams() {
    const requestId = ++currentRequest;
    main.innerHTML = '<p role="status">Loading practice exams…</p>';
    const records = await request("/api/exams");
    if (requestId!==currentRequest || location.hash!=="#exams") return;
    const active = records.find(r=>r.status==="active");
    main.innerHTML = `<h1>Practice Exams</h1><p class="muted">Timed practice built from the original midterm and an authored cumulative bank.</p>
      <p class="section">The <strong>cumulative mock final</strong> combines four original midterm questions (your highest-priority ones, since four will reappear) with eight authored questions on DP, batch QP, Riccati, recursive feasibility, invariant sets, terminal design, Lyapunov stability and LP duality. Authored questions are practice written for this app, not professor material. Scores are self-assessed against worked solutions and rubrics after submission.</p>
      ${active ? `<a class="button" href="#exam/${active.id}">Resume active exam</a>` : `<form id="start-exam">
      <label for="exam-kind">Question set</label><select id="exam-kind"><option value="final">Cumulative mock final · 4 originals + 8 authored questions</option><option value="midterm">All ten original midterm questions · 74 points</option><option value="weakness">Five priority questions</option><option value="quiz">Three-question quiz</option></select>
      <label for="exam-minutes">Time limit in minutes</label><input id="exam-minutes" type="number" min="5" max="180" value="180" required>
      <div class="bar"><button>Start timed exam</button></div><p role="status" id="exam-start-status"></p></form>`}
      <section class="section"><h2>Saved exams</h2>${records.map(r=>`<a class="lesson-row" href="#exam/${r.id}"><div>
      <strong>${r.kind==="final"?"Cumulative mock final":r.kind==="midterm"?"Midterm practice":r.kind==="quiz"?"Short quiz":"Priority practice"} · ${r.questions.length} questions</strong>
      <small>${new Date(r.started).toLocaleString()} · ${r.status}</small></div><span>${r.status==="active"?"Resume":"Review"}</span></a>`).join("")||"<p>Your completed exams will appear here.</p>"}</section>`;
    main.querySelector("#start-exam")?.addEventListener("submit",async event=>{
      event.preventDefault();
      const button=event.currentTarget.querySelector("button");
      button.disabled=true;
      try {
        const result=await request("/api/exam/start",{kind:main.querySelector("#exam-kind").value,minutes:Number(main.querySelector("#exam-minutes").value)});
        location.hash="#exam/"+result.id;
      } catch(error) {main.querySelector("#exam-start-status").textContent=error.message;button.disabled=false;}
    });
  }

  async function exam(id) {
    leave();
    const requestId=++currentRequest;
    main.innerHTML='<p role="status">Opening exam…</p>';
    let record=await request("/api/exam?id="+encodeURIComponent(id));
    if(requestId!==currentRequest || location.hash!=="#exam/"+id) return;
    const state=getState();
    const active=record.status==="active";
    let selected=record.questions[0];
    let elapsedAt=performance.now();
    const initialRemaining=record.remaining;
    const timeAt=performance.now();
    let saveQueue=Promise.resolve();
    let disposed=false;
    const draftKey="controls-exam-"+id;
    let dirtyAnswers={};
    let dirtyFlags={};
    let answerStamps={};
    let flagStamps={};
    let editClock=Math.max(Date.now()*1000,record.edit_clock);
    function stamp(){editClock=Math.max(editClock+1,Date.now()*1000);return editClock;}
    if(active) {
      try {
        const draft=JSON.parse(sessionStorage.getItem(draftKey)||"null");
        if(draft && draft.started===record.started && draft.epoch===record.epoch) {
          record.answers={...record.answers,...draft.answers};
          dirtyAnswers={...draft.answers};
          dirtyFlags={...draft.flags};
          answerStamps={...draft.edits?.answers};
          flagStamps={...draft.edits?.flags};
          for(const [question,flag] of Object.entries(draft.flags)){
            record.flags=record.flags.filter(q=>q!==Number(question));
            if(flag)record.flags.push(Number(question));
          }
        }
      } catch { sessionStorage.removeItem(draftKey); }
    }
    function accountTime() {
      const seconds=Math.floor((performance.now()-elapsedAt)/1000);
      record.times[selected]=Math.min(10800,(record.times[selected]||0)+seconds);
      elapsedAt+=seconds*1000;
    }
    function payload() {
      accountTime();
      const edits={answers:{...answerStamps},flags:{...flagStamps}};
      const patch={id:record.id,epoch:record.epoch,answers:{...dirtyAnswers},flags:{...dirtyFlags},times:{[selected]:record.times[selected]||0},edits};
      sessionStorage.setItem(draftKey,JSON.stringify({started:record.started,epoch:record.epoch,answers:dirtyAnswers,flags:dirtyFlags,edits}));
      return patch;
    }
    function save() {
      if(!active || disposed) return Promise.resolve();
      const patch=payload();
      saveQueue=saveQueue.catch(()=>{}).then(()=>request("/api/exam/save",patch)).then(()=>{
        for(const [q,answer] of Object.entries(patch.answers)){
          if(dirtyAnswers[q]===answer && answerStamps[q]===patch.edits.answers[q]){delete dirtyAnswers[q];delete answerStamps[q];}
        }
        for(const [q,flag] of Object.entries(patch.flags)){
          if(dirtyFlags[q]===flag && flagStamps[q]===patch.edits.flags[q]){delete dirtyFlags[q];delete flagStamps[q];}
        }
        sessionStorage.setItem(draftKey,JSON.stringify({started:record.started,epoch:record.epoch,answers:dirtyAnswers,flags:dirtyFlags,edits:{answers:answerStamps,flags:flagStamps}}));
      });
      return saveQueue;
    }
    function saveOnHide(){
      if(!active || disposed)return;
      const patch=payload();
      navigator.sendBeacon("/api/exam/save",new Blob([JSON.stringify(patch)],{type:"application/json"}));
    }
    function updateStatus(text) {
      if(!disposed && main.querySelector("#exam-save-status")) main.querySelector("#exam-save-status").textContent=text;
    }
    function displayQuestion() {
      const authored=record.authored?.[selected];
      const question=authored||state.questions[selected-1];
      const label=authored?`Question ${record.questions.indexOf(selected)+1} · ${esc(authored.title)} · ${authored.points} points`:`Original midterm Q${selected} · ${question.points} points`;
      main.querySelector("#exam-question").innerHTML=`<h2>${label}</h2>
        ${authored?`<p class="muted">Authored practice question (not professor material)</p><div class="problem-prompt">${mathHTML(authored.prompt)}</div>`:
        `${state.has_exam ? `<div class="question">${Array.from({length:question.prompts},(_,i)=>`<a href="/prompt/${selected}-${i+1}.webp" target="_blank" rel="noopener"><img class="prompt" src="/prompt/${selected}-${i+1}.webp" alt="Original question ${selected}, excerpt ${i+1}"></a>`).join("")}</div>`:""}
        <details><summary>Question in plain text</summary><p>${esc(question.readable)}</p></details>`}
        ${active ? `<label for="exam-answer">Your exam answer</label><textarea id="exam-answer" maxlength="20000">${esc(record.answers[selected]||"")}</textarea>
        <label class="check"><input id="exam-flag" type="checkbox" ${record.flags.includes(selected)?"checked":""}> Flag for review</label>`
        : `<h3>Your submitted answer</h3><p class="submitted-answer">${esc(record.answers[selected]||"No answer saved.")}</p>
        ${authored?`${stepsHTML(authored.steps,"Worked solution")}<h3>Grading rubric</h3><ul>${authored.rubric.map(r=>`<li>${esc(r)}</li>`).join("")}</ul>`:
        `<p><a href="/solution/${selected}" target="_blank" rel="noopener">Open official solution PDF</a></p>${stepsHTML(record.original_steps?.[selected])}`}
        <label for="exam-score">Self-assessed points, out of ${question.points}</label><input id="exam-score" type="number" min="0" max="${question.points}" step=".5" value="${record.grades[selected]??""}">
        <button id="save-score">Save score</button>`}
        <p class="muted">Recorded time on this question · ${Math.floor((record.times[selected]||0)/60)} min ${(record.times[selected]||0)%60} sec</p>`;
      main.querySelectorAll("[data-exam-question]").forEach(button=>button.setAttribute("aria-current",String(Number(button.dataset.examQuestion)===selected)));
      if(active) {
        main.querySelector("#exam-answer").addEventListener("input",event=>{
          record.answers[selected]=event.target.value;
          dirtyAnswers[selected]=event.target.value;
          answerStamps[selected]=stamp();
          updateStatus("Saving…");
          save().then(()=>updateStatus("Answers saved.")).catch(error=>updateStatus(error.message));
        });
        main.querySelector("#exam-flag").addEventListener("change",event=>{
          record.flags=record.flags.filter(q=>q!==selected);
          if(event.target.checked) record.flags.push(selected);
          dirtyFlags[selected]=event.target.checked;
          flagStamps[selected]=stamp();
          main.querySelector('[data-exam-question="'+selected+'"]').textContent=(selected>100?"A"+(selected-100):"Q"+selected)+(event.target.checked?" · flagged":"");
          save().then(()=>updateStatus("Flag saved.")).catch(error=>updateStatus(error.message));
        });
      } else main.querySelector("#save-score").addEventListener("click",async()=>{
        const value=main.querySelector("#exam-score").value;
        if(value==="") return updateStatus("Enter a score before saving.");
        try {
          await request("/api/exam/grade",{id:record.id,epoch:record.epoch,grades:{[selected]:Number(value)}});
          record=await request("/api/exam?id="+id);
          updateSummary();
          updateStatus("Score saved.");
        } catch(error) {updateStatus(error.message);}
      });
    }
    function updateSummary() {
      const max=record.questions.reduce((sum,q)=>sum+(record.authored?.[q]?.points??state.questions[q-1].points),0);
      const scored=Object.keys(record.grades).length;
      main.querySelector("#exam-summary").textContent=active ? "Solutions unlock when you submit or the time expires." :
        `${record.status==="expired"?"Time expired.":"Submitted."} ${scored} of ${record.questions.length} questions scored. Total entered points ${Object.values(record.grades).reduce((a,b)=>a+b,0)} / ${max}.`;
    }
    main.innerHTML=`<p><a href="#exams">Practice exams</a></p><h1>${active?"Timed practice":"Exam review"}</h1>
      <div class="exam-clock" id="exam-clock" role="timer" aria-label="Time remaining"></div>
      <p id="exam-summary"></p><nav class="actions" aria-label="Exam question navigation">${record.questions.map(q=>`<button class="secondary" data-exam-question="${q}">${q>100?"A"+(q-100):"Q"+q}${record.flags.includes(q)?" · flagged":""}</button>`).join("")}</nav>
      <p role="status" id="exam-save-status"></p><section class="section" id="exam-question"></section>
      ${active?'<button id="submit-exam">Finish and submit exam</button>':""}`;
    updateSummary();
    displayQuestion();
    main.querySelectorAll("[data-exam-question]").forEach(button=>button.addEventListener("click",async()=>{
      try {
        if(active) await save();
        selected=Number(button.dataset.examQuestion);
        elapsedAt=performance.now();
        displayQuestion();
      } catch(error){updateStatus(error.message);}
    }));
    let ending=false;
    async function finish(expired=false) {
      if(ending) return;
      ending=true;
      try {
        if(!expired) await save();
        await request("/api/exam/submit",{id:record.id,epoch:record.epoch});
        sessionStorage.removeItem(draftKey);
        await exam(id);
      } catch(error){ending=false;updateStatus(error.message);}
    }
    main.querySelector("#submit-exam")?.addEventListener("click",()=>{
      const button=main.querySelector("#submit-exam");
      if(button.dataset.confirm==="yes") return finish();
      button.dataset.confirm="yes";
      button.textContent="Confirm submission and lock answers";
    });
    function tick() {
      const remaining=Math.max(0,initialRemaining-Math.floor((performance.now()-timeAt)/1000));
      main.querySelector("#exam-clock").textContent=active ? `${Math.floor(remaining/3600)}:${String(Math.floor(remaining/60)%60).padStart(2,"0")}:${String(remaining%60).padStart(2,"0")}` : "";
      if(active && remaining===0) finish(true);
      else if(active && Math.floor((performance.now()-timeAt)/1000)%5===0)save().catch(error=>updateStatus(error.message));
    }
    tick();
    const clock=active?setInterval(tick,1000):null;
    window.addEventListener("pagehide",saveOnHide);
    cleanup=()=>{
      if(active && !ending)save().catch(()=>{});
      disposed=true;
      clearInterval(clock);
      window.removeEventListener("pagehide",saveOnHide);
    };
  }

  async function sheet() {
    const requestId=++currentRequest;
    main.innerHTML='<p role="status">Loading your four-page sheet…</p>';
    const data=await request("/api/sheet");
    if(requestId!==currentRequest || location.hash!=="#sheet") return;
    const state=getState();
    main.innerHTML=`<h1>Four-page Cheat Sheet</h1><p class="muted">Two physical sheets printed double-sided. Save versions as you refine your notes.</p>
      <form id="sheet-editor"><div class="actions sheet-tabs" role="tablist" aria-label="Sheet pages">${[0,1,2,3].map(i=>`<button type="button" class="secondary" role="tab" id="sheet-tab-${i}" aria-controls="sheet-panel-${i}" aria-selected="${i===0}">Page ${i+1}</button>`).join("")}</div>
      ${data.sheet.pages.map((text,i)=>`<section class="section sheet-panel" role="tabpanel" id="sheet-panel-${i}" aria-labelledby="sheet-tab-${i}" ${i?"hidden":""}><label for="sheet-${i}">Editable page ${i+1} <span class="muted" id="sheet-count-${i}">${text.length.toLocaleString()} / 9,000 characters</span></label>
      <textarea class="sheet-text" id="sheet-${i}" maxlength="9000" spellcheck="false">${esc(text)}</textarea></section>`).join("")}
      <p>Use $...$ for inline LaTeX and $$...$$ for displayed equations. Start a line with ## for a section heading. The print preview checks the four-page limit.</p>
      <div class="bar"><button>Save new version</button><button type="button" class="secondary" id="preview-sheet">Save and preview PDF</button></div><p role="status" id="sheet-status"></p></form>
      <section class="section"><h2>Add a formula</h2><p>Choose a lesson formula to append to a page, then edit its assumptions and notes.</p>
      <label for="formula-topic">Lesson</label><select id="formula-topic">${state.topics.filter(t=>!t.awaiting).map(t=>`<option value="${t.id}">${esc(t.title)}</option>`).join("")}</select>
      <label for="formula-page">Page</label><select id="formula-page">${[1,2,3,4].map(n=>`<option value="${n-1}">${n}</option>`).join("")}</select>
      <div class="bar"><button class="secondary" id="append-formula">Append formula</button></div></section>
      <section class="section"><h2>Saved versions</h2>${data.versions.map(v=>`<div class="lesson-row"><span>Version ${v.id} · ${esc(v.created)}</span><button class="secondary" data-sheet-version="${v.id}">Load copy</button></div>`).join("")||"<p>Save your first version to begin.</p>"}</section>`;
    const status=main.querySelector("#sheet-status");
    function pages(){return [0,1,2,3].map(i=>main.querySelector("#sheet-"+i).value);}
    function showPage(n){
      [0,1,2,3].forEach(i=>{
        main.querySelector("#sheet-tab-"+i).setAttribute("aria-selected",String(i===n));
        main.querySelector("#sheet-panel-"+i).hidden=i!==n;
      });
    }
    [0,1,2,3].forEach(i=>{
      main.querySelector("#sheet-tab-"+i).addEventListener("click",()=>showPage(i));
      main.querySelector("#sheet-"+i).addEventListener("input",event=>{
        main.querySelector("#sheet-count-"+i).textContent=`${event.target.value.length.toLocaleString()} / 9,000 characters`;
      });
    });
    async function save(preview=false){
      const result=await request("/api/sheet",{pages:pages()});
      if(preview) location.hash="#sheet-print/"+result.id;
      else status.textContent="Saved version "+result.id+". Your earlier versions remain available.";
    }
    main.querySelector("#sheet-editor").addEventListener("submit",event=>{event.preventDefault();save().catch(error=>status.textContent=error.message);});
    main.querySelector("#preview-sheet").addEventListener("click",()=>save(true).catch(error=>status.textContent=error.message));
    main.querySelector("#append-formula").addEventListener("click",async()=>{
      try {
        const topic=await request("/api/lesson?id="+main.querySelector("#formula-topic").value);
        const page=main.querySelector("#sheet-"+main.querySelector("#formula-page").value);
        const lines=topic.formula.split(/[,\s]*\\qquad\s*|[,\s]*\\quad\s*/).join(" \\\\ ");
        const addition=topic.title+"\n$$\\begin{gathered}"+lines+"\\end{gathered}$$\n"+topic.mistake+"\n";
        if(page.value.length+addition.length>9000) throw Error("This addition exceeds the page's editing limit. Choose another page.");
        page.value+=(page.value?"\n":"")+addition;
        showPage(Number(main.querySelector("#formula-page").value));
        page.dispatchEvent(new Event("input"));
        status.textContent="Formula appended. Review it and save a new version.";
      }catch(error){status.textContent=error.message;}
    });
    main.querySelectorAll("[data-sheet-version]").forEach(button=>button.addEventListener("click",async()=>{
      try{
        const prior=await request("/api/sheet?id="+button.dataset.sheetVersion);
        prior.sheet.pages.forEach((text,i)=>main.querySelector("#sheet-"+i).value=text);
        status.textContent="Loaded a copy of version "+button.dataset.sheetVersion+". Save a new version to keep your changes.";
      }catch(error){status.textContent=error.message;}
    }));
  }

  async function printSheet(id) {
    const requestId=++currentRequest;
    const data=await request("/api/sheet?id="+encodeURIComponent(id));
    if(requestId!==currentRequest || location.hash!=="#sheet-print/"+id) return;
    document.body.classList.add("printing");
    main.innerHTML=`<div class="print-controls"><p><a href="#sheet">Return to editor</a></p>
      <h1>Four-page print preview</h1><p>Choose “Save as PDF” in the print dialog. Use Letter paper, 100% scale and browser headers and footers off.</p>
      <button id="print-pdf">Print or save PDF</button><p role="status" id="print-status"></p></div>
      <div class="print-pages">${data.sheet.pages.map((_,i)=>`<article class="print-page" aria-label="Printable page ${i+1}"><div class="print-content" id="print-content-${i}"></div><footer>${i+1} / 4</footer></article>`).join("")}</div>`;
    data.sheet.pages.forEach((text,i)=>mathText(main.querySelector("#print-content-"+i),text));
    await document.fonts.ready;
    const overflow=[...main.querySelectorAll(".print-content")].some(node=>{
      const style=getComputedStyle(node);
      const columnWidth=(node.clientWidth-parseFloat(style.columnGap))/2;
      // Text pushed into a clipped extra column sits right of the box; KaTeX's hidden MathML copy is ignored.
      const box=node.getBoundingClientRect();
      const walker=document.createTreeWalker(node,NodeFilter.SHOW_TEXT,{acceptNode:t=>t.parentElement.closest(".katex-mathml")||!t.textContent.trim()?NodeFilter.FILTER_REJECT:NodeFilter.FILTER_ACCEPT});
      let text, hiddenColumn=false;
      while(!hiddenColumn && (text=walker.nextNode())){
        const range=document.createRange(); range.selectNodeContents(text);
        // A clipped extra column starts a full column gap past the edge; line-end slivers do not.
        hiddenColumn=[...range.getClientRects()].some(rect=>rect.width>1 && rect.left>box.right+8);
      }
      return hiddenColumn || node.scrollHeight>node.clientHeight+1 || node.scrollWidth>node.clientWidth+1 ||
        [...node.querySelectorAll(".katex-html,.katex .base,.katex .vlist-t")].some(formula=>Math.max(formula.scrollWidth,formula.getBoundingClientRect().width)>columnWidth+1);
    });
    const mathError=main.querySelector(".katex-error");
    main.querySelector("#print-pdf").disabled=overflow||Boolean(mathError);
    main.querySelector("#print-status").textContent=overflow ? "Content exceeds a page. Return to the editor and shorten it or move it to another page." : mathError ? "An equation could not be rendered. Correct its LaTeX before printing." : "All content fits exactly four printable pages.";
    main.querySelector("#print-pdf").addEventListener("click",()=>window.print());
  }
  return {exams,exam,sheet,printSheet,leave};
}
