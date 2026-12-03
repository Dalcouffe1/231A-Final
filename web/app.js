import {learningPages} from "/learning.js";
import {preparationPages} from "/preparation.js";
import {laboratoryPage} from "/laboratory.js";
import {practicePages} from "/practice.js";
import {guidedStudy} from "/guided.js";
import {mathHTML, stepsHTML} from "/math.js";
import {homeworkPages} from "/homework.js";
import {tutorPage} from "/tutor.js";

const main = document.querySelector("#main");
const theme = document.querySelector("#theme");
const esc = value => String(value ?? "").replace(/[&<>"']/g, c => ({
  "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;"
}[c]));
const videos = []; // filled from /api/videos (videos.json catalog)
let state;
let routeVersion = 0;
const learning = learningPages({main, request, esc, videos, getState:()=>state, refresh});
const preparation = preparationPages({main, request, esc, getState:()=>state, refresh});
const practice = practicePages({main,request,esc,getState:()=>state,refresh});
const guided = guidedStudy({main,esc,getState:()=>state});
const tutor = tutorPage({main,request,esc,getState:()=>state});
const homework = homeworkPages({main,request,esc,getState:()=>state,refresh});
document.documentElement.dataset.theme = localStorage.getItem("controls-color-scheme") || "dark";
theme.addEventListener("click", () => {
  const value = document.documentElement.dataset.theme === "dark" ? "light" : "dark";
  document.documentElement.dataset.theme = value;
  localStorage.setItem("controls-color-scheme", value);
  window.dispatchEvent(new Event("controls-theme-change"));
});

// Final exam: Wednesday, December 16, 2026, 3:00-6:00 PM Pacific (PST, UTC-8).
const FINAL_START = Date.parse("2026-12-16T23:00:00Z"), FINAL_END = Date.parse("2026-12-17T02:00:00Z");
function updateCountdown() {
  const node = document.querySelector("#countdown");
  if (!node) return;
  const now = Date.now();
  if (now >= FINAL_END) { node.textContent = "Final exam complete"; return; }
  if (now >= FINAL_START) { node.textContent = "Final exam in progress"; node.classList.add("urgent"); return; }
  const minutes = Math.floor((FINAL_START - now) / 60000);
  const days = Math.floor(minutes / 1440), hours = Math.floor(minutes % 1440 / 60), mins = minutes % 60;
  node.textContent = `Final in ${days ? days + "d " : ""}${hours}h ${String(mins).padStart(2, "0")}m`;
  node.setAttribute("aria-label", `Final exam in ${days} days, ${hours} hours and ${mins} minutes`);
  node.classList.toggle("urgent", days < 3);
}
updateCountdown();
setInterval(updateCountdown, 30000);

async function request(path, data, options) {
  const response = await fetch(path, options || (data === undefined ? undefined : {
    method: "POST", headers: {"Content-Type": "application/json"}, body: JSON.stringify(data)
  }));
  const result = await response.json();
  if (!response.ok) throw Error(result.error);
  return result;
}

function questionRows(questions) {
  return questions.map(q => `<a class="row" href="#q/${q.id}">
    <span class="index">${String(q.id).padStart(2, "0")}</span><span><strong>${esc(q.title)}</strong>
    <small>${q.points} points · Source pages ${q.pages.join(", ")}</small></span>
    <span class="status">${q.mastered ? "Mastered" : q.history.length ? "In progress" : "Start"}</span></a>`).join("");
}

function midterm() {
  main.innerHTML = `<h1>Midterm Mastery</h1><p class="muted">October 22, 2026 · 10 questions · 74 points</p>
    <p class="section">Mastery requires two correct independent or retention attempts on different days. Compare your submitted work with the official solution before rating it.</p>
    ${questionRows(state.questions)}
    <p class="section">Every question has a <strong>Problem variations</strong> mode with new numbers and a worked solution. Variation results are tracked separately from original-question mastery.</p>`;
}

async function variation(version) {
  main.innerHTML = '<h1>Euler stability variation</h1><p role="status">Loading the next problem…</p>';
  const sample = await request("/api/variation");
  if (version !== routeVersion) return;
  main.innerHTML = `<p><a href="#midterm">All midterm questions</a></p><h1>Euler stability variation</h1>
    <p class="muted">Generated practice · Modeled on Question 1</p>
    <div class="panel"><p>The continuous-time transition matrix is lower triangular. Its diagonal entries are −${sample.a} and −${sample.b}.</p>
      <p>For the forward Euler method, determine the upper endpoint of the open interval of positive sampling times that give asymptotic stability.</p></div>
    <form id="variation-form"><label for="cutoff">Upper endpoint</label><input type="search" id="cutoff" maxlength="32" placeholder="Decimal or fraction" required>
    <div class="bar"><button>Check answer</button></div></form><p role="status" id="variation-status"></p>`;
  main.querySelector("#variation-form").addEventListener("submit", async event => {
    event.preventDefault();
    const button = event.currentTarget.querySelector("button");
    button.disabled = true;
    const output = main.querySelector("#variation-status");
    try {
      const result = await request("/api/variation", {index:sample.index, answer:main.querySelector("#cutoff").value});
      await refresh(false);
      output.textContent = `${result.correct ? "Correct." : "Check the eigenvalue with the larger magnitude."} The open stability interval is 0 < Tₛ < ${result.cutoff}. Each diagonal entry −a gives |1 − aTₛ| < 1.`;
      button.textContent = "Next variation";
      button.type = "button";
      button.addEventListener("click", () => variation(version), {once:true});
    } catch (error) { output.textContent = error.message; }
    button.disabled = false;
  });
}

async function question(q, mode, version) {
  const modes = [["independent", "Independent attempt"], ["guided", "Guided practice"],
    ["learn", "Learn the solution"], ["retention", "Retention review"]];
  const modeLinks = modes.map(([id, label]) =>
    `<a class="button secondary" aria-current="${id === mode}" href="#q/${q.id}/${id}">${label}</a>`).join("");
  main.innerHTML = `<p><a href="#midterm">All midterm questions</a></p><h1>${q.id}. ${esc(q.title)}</h1>
    <p class="muted">${q.points} points · Original midterm pages ${q.pages.join(", ")}</p>
    <nav class="actions" aria-label="Study modes">${modeLinks}
    <a class="button secondary" href="#practice/mq${q.id}">Problem variations</a></nav>
    ${state.has_exam ? `<section class="question" aria-label="Original question">
      ${Array.from({length:q.prompts}, (_, i) => `<a href="/prompt/${q.id}-${i+1}.webp" target="_blank" rel="noopener"
        aria-label="Open question ${q.id}, excerpt ${i+1} at full size"><img class="prompt" src="/prompt/${q.id}-${i+1}.webp"
        alt="Original midterm question ${q.id}, excerpt ${i+1}."></a>`).join("")}
      </section><details><summary>Question in plain text</summary><p>${esc(q.readable)}</p></details>
      <div id="work"></div><p role="status" id="feedback"></p>`
      : '<p class="panel">Import the course archive in Course Updates to load the original question.</p>'}
    ${q.history.length ? `<details><summary>Attempt history · ${q.history.length}</summary>
      ${q.history.slice().reverse().map(a => `<div class="source"><small>${a.day} · ${a.mode} · ${a.result}</small><p>${esc(a.answer)}</p>${a.result === "ungraded" ? `<button data-resume="${a.id}" class="secondary">Resume assessment</button>` : ""}</div>`).join("")}</details>` : ""}`;
  if (!state.has_exam) return;
  const work = document.querySelector("#work");
  const feedback = document.querySelector("#feedback");
  async function reveal(attempt, revealMode = mode) {
    const result = await request("/api/reveal", {question:q.id, attempt, mode:revealMode});
    if (version !== routeVersion) return;
    work.innerHTML = `<section class="panel"><h2>Solution</h2>
      <p><a href="/solution/${q.id}" target="_blank" rel="noopener">Open official solution PDF</a></p>
      <div class="source"><small>Summary</small><p>${esc(result.explanation)}</p></div>
      ${stepsHTML(result.steps)}
      <p><a href="#practice/mq${q.id}">Try a verified variation of this question</a></p>
      ${attempt ? '<form id="grade"><label for="assessment">How did your answer compare?</label><select id="assessment" required><option value="">Choose an assessment</option><option value="correct">Correct</option><option value="partial">Partially correct</option><option value="incorrect">Incorrect</option></select><div class="bar"><button>Save assessment</button></div></form>' : ""}</section>`;
    work.querySelector("#grade")?.addEventListener("submit", async event => {
      event.preventDefault();
      try {
        await request("/api/assess", {id:attempt, result:work.querySelector("#assessment").value});
        await refresh();
      } catch (error) { feedback.textContent = error.message; }
    });
  }
  main.querySelectorAll("[data-resume]").forEach(button => button.addEventListener("click", () =>
    reveal(Number(button.dataset.resume), "independent").catch(error => feedback.textContent = error.message)));
  if (mode === "learn") return reveal();
  work.innerHTML = `${mode === "guided" ? '<button class="secondary" id="hint">Reveal next hint</button><ol id="hints"></ol>' : ""}
    <form id="attempt"><label for="answer">Your answer</label>
    <p class="muted">Use plain text or LaTeX notation for your derivation.</p><textarea id="answer" maxlength="20000" required></textarea>
    <div class="bar"><button>Submit and unlock solution</button></div></form>`;
  const hint = work.querySelector("#hint");
  if (hint) {
    let revealed = 0;
    hint.addEventListener("click", async () => {
      hint.disabled = true;
      try {
        const {hints} = await request("/api/reveal", {question:q.id, mode:"guided"});
        work.querySelector("#hints").insertAdjacentHTML("beforeend", `<li>${esc(hints[revealed++])}</li>`);
        hint.disabled = revealed >= hints.length;
      } catch (error) { hint.disabled = false; feedback.textContent = error.message; }
    });
  }
  work.querySelector("#attempt").addEventListener("submit", async event => {
    event.preventDefault();
    const button = event.currentTarget.querySelector("button");
    button.disabled = true;
    try {
      const result = await request("/api/attempt", {question:q.id, mode, answer:work.querySelector("#answer").value});
      feedback.textContent = "Attempt saved.";
      await reveal(result.id, "independent");
    } catch (error) { button.disabled = false; feedback.textContent = error.message; }
  });
}

function videoLibrary() {
  main.innerHTML = `<h1>Video Library</h1><p class="muted">${videos.length} external video lectures. ${videos.filter(v=>v[8]==="oembed").length} were verified on November 30 against YouTube's oEmbed record (exact title and channel); the rest come from the earlier verified catalog. External resources, not course material. Watching does not count toward mastery.</p>
    <label for="video-search">Search by topic, title, or instructor</label><input id="video-search" type="search">
    <div class="form-pair"><div><label for="video-module">Module</label><select id="video-module"><option value="">All modules</option>${["Modeling","Optimization","Optimal Control","Receding Horizon Control"].map(m=>`<option>${m}</option>`).join("")}</select></div>
    <div><label for="video-difficulty">Difficulty</label><select id="video-difficulty"><option value="">All levels</option><option>Foundation</option><option>Intermediate</option><option>Advanced</option></select></div></div>
    <label class="check"><input id="bookmarks-only" type="checkbox"> Bookmarked only</label>
    <p class="muted">Verified links are cached in this catalog. Finding new videos requires an online search and verification.</p>
    <div id="video-results"></div>`;
  const results = main.querySelector("#video-results");
  function list(query) {
    const matches = videos.filter(v => (v.slice(0, 4).join(" ")+" "+v[5].join(" ")).toLowerCase().includes(query.toLowerCase())
      &&(!main.querySelector("#video-module").value||v[0]===main.querySelector("#video-module").value)
      &&(!main.querySelector("#video-difficulty").value||v[6]===main.querySelector("#video-difficulty").value)
      &&(!main.querySelector("#bookmarks-only").checked||JSON.parse(localStorage.getItem(v[4])||"{}").bookmark));
    const filtering = Boolean(query || main.querySelector("#video-module").value || main.querySelector("#video-difficulty").value || main.querySelector("#bookmarks-only").checked);
    const card = ([module, title, author, focus, url, topics, difficulty, duration]) => {
      const saved = JSON.parse(localStorage.getItem(url) || "{}");
      return `<article class="source video-card" data-url="${esc(url)}"><small>${esc(author)} · ${esc(difficulty)}${duration ? " · " + esc(duration) : ""}</small><h3><a href="${esc(url)}" target="_blank" rel="noopener">${esc(title)}</a></h3>
        <p>${esc(focus)}</p><p class="video-topics">${topics.map(id=>`<a href="#lesson/${id}">${esc(state.topics.find(t=>t.id===id)?.title||id)}</a>`).join(" · ")}</p>
        <div class="actions"><label><input data-key="bookmark" type="checkbox" ${saved.bookmark ? "checked" : ""}> Bookmarked</label>
        <label><input data-key="watched" type="checkbox" ${saved.watched ? "checked" : ""}> Watched</label></div>
        <details ${saved.notes ? "open" : ""}><summary>Personal notes</summary><label class="visually-hidden" for="notes-${esc(url)}">Notes for ${esc(title)}</label><textarea id="notes-${esc(url)}" data-key="notes">${esc(saved.notes)}</textarea></details></article>`;
    };
    const modules = [...new Set(matches.map(v => v[0]))];
    results.innerHTML = modules.map(module => {
      const group = matches.filter(v => v[0] === module);
      return `<details class="group-list" ${filtering ? "open" : ""}><summary><h2 class="group-title">${esc(module)}</h2> <span class="muted">${group.length} videos</span></summary>${group.map(card).join("")}</details>`;
    }).join("") || "<p>No matching videos.</p>";
    results.querySelectorAll("article").forEach(article => article.addEventListener("change", event => {
      const url = article.dataset.url;
      const saved = JSON.parse(localStorage.getItem(url) || "{}");
      saved[event.target.dataset.key] = event.target.type === "checkbox" ? event.target.checked : event.target.value;
      localStorage.setItem(url, JSON.stringify(saved));
    }));
  }
  main.querySelector("#video-search").addEventListener("input", event => list(event.target.value));
  main.querySelectorAll("#video-module,#video-difficulty,#bookmarks-only").forEach(node=>node.addEventListener("change",()=>list(main.querySelector("#video-search").value)));
  list("");
}

function courseUpdates(initial) {
  main.innerHTML = `<h1>Course Updates</h1><p class="muted">${state.sources.length} indexed files · ${state.sources.reduce((n, s) => n + s.passages, 0)} pages and notebook cells</p>
    <section class="section"><h2>Search course material</h2>
      <form id="search"><label for="query">Topic or source name</label><div class="search"><input id="query" type="search" value="${esc(initial)}"><button>Search</button></div></form>
      <div id="search-results" aria-live="polite"></div></section>
    <section class="section"><h2>Add course files</h2><div class="upload" id="drop">
      <label for="upload">Choose or drop course documents, notebooks, images, or ZIP files</label>
      <input id="upload" type="file" multiple accept=".pdf,.ipynb,.txt,.md,.zip,.pptx,.docx,.png,.jpg,.jpeg,.webp">
      <p class="muted">PDF, PowerPoint, Word, Markdown, text and notebooks are indexed. Image text awaits visual review.</p>
      <label for="replaces-source">Document being revised</label><select id="replaces-source"><option value="">Match a unique filename, or add a new source</option>
      ${state.sources.filter(s=>s.active).map(s=>`<option value="${s.id}">${esc(s.name)}</option>`).join("")}</select>
      <p id="upload-status" role="status"></p></div>
      <p><a href="#intelligence">Paste a professor announcement</a> to review its study implications.</p></section>
    <details><summary>Backup and restore</summary>
    <p>Download a database backup containing your course sources, lesson notes, attempts, announcements, practice exams and cheat-sheet versions.</p>
    <p><a class="button secondary" href="/api/backup" download>Download database backup</a></p>
    <p class="muted">Video bookmarks and notes currently use this browser’s storage. Export them separately below.</p>
    <div class="bar"><button id="export-browser" class="secondary">Export browser study data</button></div>
    <label for="restore-browser">Restore browser study data</label><input id="restore-browser" type="file" accept=".json">
    <label for="restore-db">Restore a database backup</label><input id="restore-db" type="file" accept=".sqlite">
    <p>This replaces the app’s database. A copy of the current database is retained locally in data/backups.</p>
    <button id="restore-confirm" class="secondary" disabled>Choose a backup first</button><p role="status" id="backup-status"></p></details>
    <details><summary>Update history</summary><div id="update-history"></div></details>
    <h2>Source inventory</h2><p><a href="/api/content-index" download>Download the page and cell index</a></p><div id="inventory"></div>`;
  function inventory() {
    const folders = [...new Set(state.sources.map(s => s.name.includes("/") ? s.name.split("/")[0] : "Other files"))];
    const row = s => `<article class="source">
      <a href="/source/${s.id}" target="_blank" rel="noopener">${esc(s.name)}</a>
      <small class="tag">${s.active ? "Active" : "Archived version"} · ${s.passages} entries${s.empty ? ` · ${s.empty} without extractable text` : ""} · imported ${esc(s.added.slice(0,10))}</small>
      <button class="secondary" data-source="${s.id}" data-active="${!s.active}">${s.active ? "Archive this version" : "Restore this version"}</button></article>`;
    main.querySelector("#inventory").innerHTML = folders.map(folder => {
      const group = state.sources.filter(s => (s.name.includes("/") ? s.name.split("/")[0] : "Other files") === folder);
      return `<details class="group-list"><summary><strong>${esc(folder)}</strong> <span class="muted">${group.length} files</span></summary>${group.map(row).join("")}</details>`;
    }).join("") || "<p>Import the course archive to populate the source index.</p>";
    main.querySelectorAll("[data-source]").forEach(button=>button.addEventListener("click",async()=>{
      button.disabled = true;
      try {
        await request("/api/source-state",{id:Number(button.dataset.source),active:button.dataset.active==="true"});
        await refresh(false);
        inventory();
      } catch(error) {button.textContent=error.message;button.disabled=false;}
    }));
  }
  inventory();
  const backupStatus=main.querySelector("#backup-status");
  main.querySelector("#export-browser").addEventListener("click",()=>{
    const keys=["controls-color-scheme",...videos.map(v=>v[4])];
    const data=Object.fromEntries(keys.map(key=>[key,localStorage.getItem(key)]).filter(([,value])=>value!==null));
    const url=URL.createObjectURL(new Blob([JSON.stringify({format:"controls-browser-v1",data},null,2)],{type:"application/json"}));
    const link=document.createElement("a");
    link.href=url;link.download="controls-browser-study-data.json";link.click();
    setTimeout(()=>URL.revokeObjectURL(url),1000);
  });
  main.querySelector("#restore-browser").addEventListener("change",async event=>{
    try {
      const file=event.target.files[0];
      if(!file||file.size>2_000_000) throw Error("Choose a browser study-data JSON file smaller than 2 MB.");
      const data=JSON.parse(await file.text());
      if(data.format!=="controls-browser-v1"||!data.data||typeof data.data!=="object") throw Error("This file is not browser study data.");
      const allowed=new Set(["controls-color-scheme","controls-theme",...videos.map(v=>v[4])]);
      for(const [key,value] of Object.entries(data.data)){
        if(!allowed.has(key)||typeof value!=="string") throw Error("The file contains unsupported study-data entries.");
        if(!key.startsWith("controls-")) JSON.parse(value);
      }
      for(const [key,value] of Object.entries(data.data)) localStorage.setItem(key,value);
      document.documentElement.dataset.theme=localStorage.getItem("controls-color-scheme")||"dark";
      backupStatus.textContent="Browser study data restored.";
    }catch(error){backupStatus.textContent=error.message;}
  });
  const restore=main.querySelector("#restore-confirm");
  main.querySelector("#restore-db").addEventListener("change",event=>{
    restore.disabled=!event.target.files.length;
    restore.textContent="Replace the database with this backup";
  });
  restore.addEventListener("click",async()=>{
    restore.disabled=true;
    backupStatus.textContent="Validating and restoring backup…";
    try {
      await request("/api/restore",undefined,{method:"POST",body:main.querySelector("#restore-db").files[0],headers:{"Content-Type":"application/octet-stream"}});
      await refresh(false);inventory();
      backupStatus.textContent="Database restored. The previous database is saved in data/backups.";
    }catch(error){backupStatus.textContent=error.message;restore.disabled=false;}
  });
  request("/api/events").then(events=>{
    if(!main.querySelector("#update-history")) return;
    main.querySelector("#update-history").innerHTML=events.map(e=>{
      const detail=JSON.parse(e.detail);
      return `<p class="source">${esc(e.created)} · ${esc(e.action)} · ${esc(detail.name||"Announcement "+detail.id)}</p>`;
    }).join("")||"<p>No update actions recorded yet.</p>";
  }).catch(error=>{if(main.querySelector("#update-history")) main.querySelector("#update-history").textContent=error.message;});
  const search = main.querySelector("#search");
  async function find() {
    const output = main.querySelector("#search-results");
    const query = search.querySelector("input").value.trim();
    output.textContent = "Searching…";
    try {
      const results = await request("/api/search?q=" + encodeURIComponent(query));
      output.innerHTML = results.map(s => {
        const page = /^Page (\d+)$/.exec(s.label);
        return `<article class="source"><a href="/source/${s.id}${page ? "#page=" + page[1] : ""}" target="_blank" rel="noopener">${esc(s.name)}</a>
        <small class="tag">${esc(s.label)}</small><p>${esc(s.excerpt)}</p></article>`;
      }).join("") || "<p>No indexed matches. Try a shorter term or inspect the original source.</p>";
    } catch (error) { output.textContent = error.message; }
  }
  search.addEventListener("submit", event => { event.preventDefault(); find(); });
  if (initial) find();
  const drop = main.querySelector("#drop");
  let busy = false;
  async function upload(files) {
    if (busy || !files.length) return;
    busy = true;
    const status = drop.querySelector("#upload-status");
    const messages = [];
    const replacement=drop.querySelector("#replaces-source").value;
    if(replacement && (files.length!==1 || files[0].name.toLowerCase().endsWith(".zip"))){
      status.textContent="Choose one revised document when selecting a replacement. ZIP uploads match their internal file paths.";
      busy=false;
      return;
    }
    for (const file of files) {
      status.textContent = "Indexing " + file.name + "…";
      try {
        const name = JSON.stringify(file.name).replace(/[^\x20-\x7E]/g, c => "\\u" + c.charCodeAt(0).toString(16).padStart(4,"0"));
        const result = await request("/api/import", undefined, {
          method:"POST", body:file, headers:{"X-Upload-Name":name, "Content-Type":"application/octet-stream",...(replacement?{"X-Replaces-Source":replacement}:{})}
        });
        messages.push(`${file.name} · ${result.added} new sources`);
      } catch (error) { messages.push(`${file.name} · ${error.message}`); }
    }
    try {
      state = await request("/api/state");
      if (drop.isConnected) inventory();
    } catch (error) { messages.push(error.message); }
    status.textContent = messages.join(" · ");
    busy = false;
    drop.querySelector("input").value = "";
  }
  drop.querySelector("input").addEventListener("change", event => upload([...event.target.files]));
  drop.addEventListener("dragover", event => {event.preventDefault(); drop.classList.add("dragging");});
  drop.addEventListener("dragleave", () => drop.classList.remove("dragging"));
  drop.addEventListener("drop", event => {event.preventDefault(); drop.classList.remove("dragging"); upload([...event.dataTransfer.files]);});
}

function route() {
  if (location.hash === "#main") return;
  preparation.leave();
  const version = ++routeVersion;
  const [page, argument, mode] = location.hash.slice(1).split("/");
  const top = ["q", "variation"].includes(page) ? "midterm" : page==="lesson" ? "curriculum" : page==="exam" ? "exams" : page==="sheet-print" ? "sheet" : page || "home";
  document.querySelectorAll(".rail nav a").forEach(a => a.getAttribute("href") === "#" + top
    ? a.setAttribute("aria-current", "page") : a.removeAttribute("aria-current"));
  for (const [id,pages] of [['resource-nav',['sheet','lab','videos','tutor','sources']],['exam-nav',['midterm','exams','intelligence']]]) {
    const group=document.getElementById(id), active=pages.includes(top);
    group.open=active && matchMedia('(min-width:741px)').matches;
    group.querySelector('summary').classList.toggle('contains-current',active);
  }
  const journeyLink=document.querySelector('.journey-link');
  if(top==='journey') journeyLink.setAttribute('aria-current','page');
  else journeyLink.removeAttribute('aria-current');
  document.querySelector('#page-location').textContent = `ME C231A · ${{home:'Your study space',curriculum:'Learn',practice:'Practice',homework:'Homework problems',tutor:'AI tutor',midterm:'Midterm mastery',planner:'Study plan',journey:'Your study journey'}[top] || 'Your study space'}`;
  if (page === "q" && state.questions[Number(argument)-1]) {
    question(state.questions[Number(argument)-1],
      ["learn", "guided", "retention"].includes(mode) ? mode : "independent", version)
      .catch(error => { if (version === routeVersion) main.textContent = error.message; });
  } else if (page === "variation") {
    variation(version).catch(error => { if (version === routeVersion) main.textContent = error.message; });
  } else if (page === "midterm") midterm();
  else if (page === "curriculum") learning.curriculum(argument);
  else if (page === "journey") guided.journey();
  else if (page === "lesson") learning.lesson(argument).catch(showError);
  else if (page === "intelligence") learning.intelligence().catch(showError);
  else if (page === "planner") learning.planner().catch(showError);
  else if (page === "exams") preparation.exams().catch(showError);
  else if (page === "exam") preparation.exam(argument).catch(showError);
  else if (page === "sheet") preparation.sheet().catch(showError);
  else if (page === "sheet-print") preparation.printSheet(argument).catch(showError);
  else if (page === "lab") laboratoryPage({main,request,esc,kind:argument||"modeling"}).catch(showError);
  else if (page === "practice") practice.render(argument).catch(showError);
  else if (page === "homework") (argument ? homework.item(decodeURIComponent(argument)) : homework.list()).catch(showError);
  else if (page === "videos") videoLibrary();
  else if (page === "tutor") tutor().catch(showError);
  else if (page === "sources") courseUpdates(argument ? decodeURIComponent(argument) : "");
  else guided.overview();
}

function showError(error) {
  main.innerHTML = `<h1>Could not load this page</h1><p role="alert">${esc(error.message)}</p><a href="#home">Return to overview</a>`;
}

async function refresh(render = true) {
  const previous = state?.rewards;
  state = await request("/api/state");
  if (!videos.length) {
    try {
      const catalog = await request("/api/videos");
      videos.push(...catalog.map(v => [v.module, v.title, v.channel, v.value, v.url, v.topics, v.difficulty, v.duration, v.verified]));
    } catch { /* the library shows an empty-state message */ }
  }
  guided.updateShell(previous);
  if (render) route();
}
window.addEventListener("hashchange", () => { if (state) { route(); main.focus(); } });
refresh().catch(error => main.textContent = error.message);
