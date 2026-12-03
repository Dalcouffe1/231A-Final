export function learningPages({main, request, esc, videos, getState, refresh}) {
  let requestId = 0;
  const modules = ["Modeling", "Optimization", "Optimal Control", "Receding Horizon Control"];
  function sourceLink(source) {
    const page = /^Page (\d+)$/.exec(source.label);
    return `<a href="/source/${source.id}${page ? "#page=" + page[1] : ""}" target="_blank" rel="noopener">${esc(source.name)} · ${esc(source.label)}</a>`;
  }
  function math(formula) {
    main.querySelectorAll("[data-formula]").forEach(node => {
      if (window.katex) window.katex.render(formula, node, {displayMode:true, throwOnError:false, trust:false});
      else node.textContent = formula;
    });
  }
  function curriculum(selected) {
    const state = getState();
    const completed = state.topics.filter(t => t.completed).length;
    main.innerHTML = `<h1>Curriculum</h1><p class="muted">${completed} of ${state.topics.length} lesson reviews completed</p>
      <p class="section">Read a lesson, work an example, then test yourself. Earn 25 XP for each first lesson review.</p>
      ${modules.map((module, index) => `<details class="module-details" ${(selected===undefined?index===0:Number(selected)===index)?'open':''}><summary>${module}<small>${state.topics.filter(t=>t.module===index && t.completed).length} / ${state.topics.filter(t=>t.module===index).length} reviewed</small></summary>
      ${state.topics.filter(t => t.module===index).map(t => `<a class="lesson-row" href="#lesson/${t.id}">
        <div><strong>${esc(t.title)}</strong><small>${t.difficulty} · ${t.source_count} matching source files${t.new_count ? ` · ${t.new_count} new to review` : ""}</small></div>
        <span class="status">${t.awaiting ? "Course review pending" : t.completed ? "Reviewed" : "Open lesson"}</span></a>`).join("")}</details>`).join("")}`;
  }

  async function lesson(id) {
    const current = ++requestId;
    main.innerHTML = '<p role="status">Loading lesson…</p>';
    const topic = await request("/api/lesson?id=" + encodeURIComponent(id));
    if (current !== requestId || location.hash !== "#lesson/" + id) return;
    const state = getState();
    const prerequisite = topic.prerequisites.map(key => state.topics.find(t => t.id===key)).filter(Boolean);
    main.innerHTML = `<p><a href="#curriculum">${esc(topic.module_name)}</a></p>
      <h1>${esc(topic.title)}</h1><p class="muted">${topic.difficulty} · Authored study explanation</p>
      ${prerequisite.length ? `<p class="section">Builds on ${prerequisite.map(t => `<a href="#lesson/${t.id}">${esc(t.title)}</a>`).join(", ")}.</p>` : ""}
      <section class="section"><h2>What you’ll learn</h2><ul>${topic.objectives.map(t => `<li>${esc(t)}</li>`).join("")}</ul></section>
      ${topic.awaiting ? '<p class="panel">This topic is mentioned in the indexed course material. A course-specific lesson awaits a review of the detailed lecture content.</p>'
        : `<section class="section"><h2>Intuition</h2><p>${esc(topic.intuition)}</p></section>
           <section class="section"><h2>Mathematical theory</h2><p>${esc(topic.theory)}</p>
           <div class="equation" data-formula tabindex="0" aria-label="Mathematical formulation"></div></section>
           <details class="example"><summary>Work through the example</summary><p>${esc(topic.example)}</p>
           ${topic.questions.length ? `<p><a href="#q/${topic.questions[0]}/learn">Explore the original question and official solution</a></p>` : ""}</details>
           <section class="section"><h2>Common mistake</h2><p>${esc(topic.mistake)}</p></section>
           <section class="section"><h2>Practice independently</h2>
           ${topic.questions.length ? `<p>Use the original problems to check whether you can apply this method.</p><div class="actions">
           ${topic.questions.map(q => `<a class="button secondary" href="#q/${q}">Question ${q}</a>`).join("")}</div>` :
           '<p>Write the assumptions and reconstruct the formulation above from memory. Check each step against the linked sources.</p>'}
           ${id==="euler" ? '<a href="#variation">Try a generated sampling-time problem</a>' : ""}</section>`}
      ${topic.references.length ? `<section class="section"><h2>Reviewed course references</h2><ul>
      ${topic.references.map(s => `<li>${sourceLink(s)}</li>`).join("")}</ul></section>` : ""}
      <details><summary>Find related course material · ${topic.sources.length} page and cell matches</summary>
        <p class="muted">Keyword matches help locate material. Open the original to check equations and annotations.</p>
        ${topic.sources.map(s => `<article class="source">${sourceLink(s)}<p>${esc(s.excerpt)}</p></article>`).join("") || "<p>Additional material is needed for this topic.</p>"}</details>
      <section class="section"><h2>Recommended videos</h2>${videos.filter(v => v[5].includes(topic.id)).slice(0,4).map(v => `<article class="source">
        <a href="${v[4]}" target="_blank" rel="noopener">${esc(v[1])}</a><small class="tag">${esc(v[2])}</small><p>${esc(v[3])}</p></article>`).join("") || '<p>Additional topic-specific videos are awaiting verification.</p>'}
      <p><a href="#videos">Open the Video Library</a></p></section>
      <section class="section"><h2>Your lesson notes</h2>
      ${topic.progress.completed && topic.new_sources.length ? `<p class="panel">${topic.new_sources.length} new matching source files arrived after your last review. Review the new material and save again to acknowledge it.</p>` : ""}
      <form id="lesson-notes"><label for="notes">Notes and questions</label><textarea id="notes" maxlength="20000">${esc(topic.progress.notes)}</textarea>
      <label class="check"><input id="completed" type="checkbox" ${topic.progress.completed ? "checked" : ""}> I have reviewed this lesson</label>
      <div class="bar"><button>Save lesson review</button></div><p role="status" id="lesson-status"></p></form></section>`;
    if (topic.formula) math(topic.formula);
    main.querySelector("#lesson-notes").addEventListener("submit", async event => {
      event.preventDefault();
      const button = event.currentTarget.querySelector("button");
      const status = event.currentTarget.querySelector('#lesson-status');
      button.disabled = true;
      try {
        await request("/api/lesson", {topic:id,completed:main.querySelector("#completed").checked,notes:main.querySelector("#notes").value});
        await refresh(false);
        status.textContent = "Saved your notes and current source review.";
      } catch (error) { status.textContent = error.message; }
      button.disabled = false;
    });
  }

  async function intelligence() {
    const current = ++requestId;
    main.innerHTML = '<p role="status">Loading exam information…</p>';
    const data = await request("/api/intelligence");
    if (current !== requestId || location.hash!=="#intelligence") return;
    const state = getState();
    main.innerHTML = `<h1>Exam Intelligence</h1>
      <section class="section"><h2>Final exam</h2><p>December 16, 2026 · 3–6 PM Pacific · 180 minutes</p>
      <p>Cumulative coverage · Four pages of notes, two sheets printed double-sided</p>
      <p class="muted">Exam details supplied in your course brief.</p></section>
      <section class="section"><h2>Midterm repeats</h2>
      <p>${data.info.repeats.length ? `Confirmed question numbers in your approved announcement: ${data.info.repeats.join(", ")}.` : "The professor announcement supplied in your brief states that four identical midterm questions will return. Their numbers remain unspecified."}</p>
      <p><a href="#midterm">Review all ten original questions</a></p></section>
      <section class="section"><h2>Add an announcement</h2><p>Record the evidence and review its study implications before applying them.</p>
      <form id="announcement"><label for="announcement-text">Announcement text</label><textarea id="announcement-text" required maxlength="12000"></textarea>
        <div class="form-pair"><div><label for="announcement-source">Source or announcement title</label><input id="announcement-source" required maxlength="500" placeholder="Professor announcement, November 18"></div>
        <div><label for="announcement-day">Date</label><input id="announcement-day" type="date" value="${state.today}" required></div></div>
        <label for="announcement-kind">Evidence category</label><select id="announcement-kind"><option value="confirmed">Confirmed professor instruction</option><option value="hint">Professor hint</option><option value="speculation">Personal speculation</option><option value="generated">AI-generated interpretation</option></select>
        <div class="form-pair"><div><label for="announcement-topic">Related topic</label><select id="announcement-topic"><option value="">General exam information</option>${state.topics.map(t => `<option value="${t.id}">${esc(t.title)}</option>`).join("")}</select></div>
        <div><label for="announcement-impact">Study implication</label><select id="announcement-impact"><option value="neutral">Record only</option><option value="emphasize">Increase priority</option><option value="deemphasize">Reduce priority</option></select></div></div>
        <label for="announcement-repeats">Repeat question numbers, if explicitly identified</label><input id="announcement-repeats" placeholder="2, 4, 7, 10">
        <div class="bar"><button>Save for review</button></div><p role="status" id="announcement-status"></p></form></section>
      <section class="section"><h2>Announcement history</h2><div id="announcements">
      ${data.announcements.map(a => `<article class="panel"><h3>${esc(a.source)}</h3>
        <small>${a.day} · ${a.kind} · ${a.status}</small><p class="announcement-text">${esc(a.text)}</p>
        <p>Study implication · ${a.topic ? esc(state.topics.find(t=>t.id===a.topic)?.title) + " · " : ""}${a.impact==="emphasize" ? "Increase priority" : a.impact==="deemphasize" ? "Reduce priority" : "Record only"}${a.repeats.length ? " · Repeat questions "+a.repeats.join(", ") : ""}</p>
        ${a.status==="pending" && ["confirmed","hint"].includes(a.kind) ? `<div class="bar"><button data-activate="${a.id}">Apply study implications</button></div><div id="conflict-${a.id}" role="status"></div>` : ""}</article>`).join("") || "<p>No announcements saved yet.</p>"}
      </div></section>`;
    main.querySelector("#announcement").addEventListener("submit", async event => {
      event.preventDefault();
      const status = main.querySelector("#announcement-status");
      const repeatText = main.querySelector("#announcement-repeats").value.trim();
      const repeats = repeatText ? repeatText.split(",").map(x=>Number(x.trim())) : [];
      const button = event.currentTarget.querySelector("button");
      button.disabled = true;
      try {
        await request("/api/announcement", {text:main.querySelector("#announcement-text").value,
          source:main.querySelector("#announcement-source").value,day:main.querySelector("#announcement-day").value,
          kind:main.querySelector("#announcement-kind").value,topic:main.querySelector("#announcement-topic").value,
          impact:main.querySelector("#announcement-impact").value,repeats});
        await intelligence();
        main.querySelector("#announcement-status").textContent = "Saved. Review the announcement below before applying its implications.";
      } catch (error) { status.textContent = error.message; button.disabled = false; }
    });
    main.querySelectorAll("[data-activate]").forEach(button => button.addEventListener("click", async () => {
      const id = Number(button.dataset.activate);
      const output = main.querySelector("#conflict-"+id);
      button.disabled = true;
      try {
        await request("/api/announcement/activate", {id,resolve:false});
        await refresh(false);
        await intelligence();
      } catch (error) {
        output.textContent = error.message;
        if (error.message.startsWith("This conflicts")) {
          const approval = document.createElement("button");
          approval.className = "secondary";
          approval.textContent = "Approve replacement after reviewing both sources";
          output.append(document.createElement("br"),approval);
          approval.addEventListener("click", async () => {
            approval.disabled = true;
            try {
              await request("/api/announcement/activate",{id,resolve:true});
              await refresh(false);
              await intelligence();
            } catch (failure) { output.textContent = failure.message; button.disabled = false; }
          }, {once:true});
        } else button.disabled = false;
      }
    }));
  }

  async function planner() {
    const current = ++requestId;
    main.innerHTML = '<p role="status">Preparing study plan…</p>';
    const plan = await request("/api/plan");
    if (current !== requestId || location.hash!=="#planner") return;
    const days = ["Mon","Tue","Wed","Thu","Fri","Sat","Sun"];
    main.innerHTML = `<h1>Study Planner</h1><p class="muted">Recommendations use due reviews, midterm attempts, approved announcements and new sources.</p>
      <details><summary>Study availability · ${plan.settings.minutes} minutes per study day</summary>
      <form id="availability"><label for="minutes">Available minutes per day</label><input id="minutes" type="number" min="15" max="480" step="1" value="${plan.settings.minutes}" required>
      <fieldset><legend>Available days</legend><div class="actions">${days.map((name,index)=>`<label class="check"><input name="day" type="checkbox" value="${index}" ${plan.settings.days.includes(index)?"checked":""}> ${name}</label>`).join("")}</div></fieldset>
      <label for="intensity">Practice intensity</label><select id="intensity"><option value="gentle">Gentle · 20-minute practice blocks</option><option value="balanced">Balanced · 25-minute practice blocks</option><option value="intensive">Intensive · 30-minute practice blocks</option></select>
      <div class="bar"><button>Update plan</button></div><p role="status" id="plan-status"></p></form></details>
      <section class="section"><h2>Recommended next</h2>${plan.recommendations.map(t=>`<a class="lesson-row" href="${t.href}"><div><strong>${esc(t.title)}</strong><small>${esc(t.reason)}</small></div><span>Open</span></a>`).join("")}</section>
      <section class="section"><h2>Through the final</h2><p class="muted">The schedule rotates recommended work through your available time. Revisit it after recording new attempts or course updates.</p>
      ${plan.days.map((day,index)=>`<details ${index===0?"open":""}><summary>${new Date(day.day+"T12:00:00").toLocaleDateString(undefined,{weekday:"long",month:"short",day:"numeric"})} · ${day.tasks.reduce((sum,t)=>sum+t.minutes,0)} minutes</summary>
      ${day.tasks.map(t=>`<a class="lesson-row" href="${t.href}"><span>${esc(t.title)}</span><span>${t.minutes} min</span></a>`).join("")}</details>`).join("") || "<p>No study days remain before this exam date with your current availability.</p>"}</section>`;
    main.querySelector("#intensity").value = plan.settings.intensity;
    main.querySelector("#availability").addEventListener("submit", async event => {
      event.preventDefault();
      try {
        await request("/api/settings", {minutes:Number(main.querySelector("#minutes").value),
          days:[...main.querySelectorAll('[name="day"]:checked')].map(n=>Number(n.value)),intensity:main.querySelector("#intensity").value});
        await planner();
      } catch (error) { main.querySelector("#plan-status").textContent = error.message; }
    });
  }
  return {curriculum,lesson,intelligence,planner};
}
