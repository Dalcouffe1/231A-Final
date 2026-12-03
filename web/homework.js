import {cellsHTML} from "/math.js";

const TOPIC_LABEL = id => id.replace(/-/g, " ");

export function homeworkPages({main, request, esc, getState, refresh}) {
  let requestId = 0;
  const filters = {assignment: "", kind: "written", status: "all"};

  function statusOf(item) {
    const last = item.attempts.at(-1);
    return !last ? "new" : last.result;
  }

  async function list() {
    const current = ++requestId;
    main.innerHTML = '<p role="status">Loading homework problems…</p>';
    const items = await request("/api/homework");
    if (current !== requestId || !location.hash.startsWith("#homework")) return;
    const assignments = [...new Set(items.map(i => i.assignment))];
    main.innerHTML = `<h1>Homework problems</h1>
      <p class="muted">Written deliverables from the course homework notebooks, with the posted solution cells. Course-provided material.</p>
      <p class="section">Write your answer first, then reveal the official solution and rate yourself. Results count toward topic weakness tracking alongside generated practice. Code deliverables and the scanned lab worksheets are available under <em>Problem type</em>.</p>
      <div class="form-pair">
        <div><label for="hw-assignment">Assignment</label><select id="hw-assignment"><option value="">All assignments</option>${assignments.map(a => `<option ${filters.assignment === a ? "selected" : ""}>${a}</option>`).join("")}</select></div>
        <div><label for="hw-kind">Problem type</label><select id="hw-kind">
          <option value="written">Written homework deliverables</option><option value="code">Code homework deliverables</option>
          <option value="scan">Lab worksheets (scanned)</option><option value="">Everything</option></select></div>
        <div><label for="hw-status">History</label><select id="hw-status"><option value="all">All problems</option><option value="new">Not attempted</option>
          <option value="missed">Partially correct or incorrect</option><option value="ungraded">Awaiting self-assessment</option></select></div>
      </div>
      <p class="muted" id="hw-count" role="status"></p>
      <section class="section" id="hw-list"></section>`;
    main.querySelector("#hw-kind").value = filters.kind;
    main.querySelector("#hw-status").value = filters.status;
    function render() {
      filters.assignment = main.querySelector("#hw-assignment").value;
      filters.kind = main.querySelector("#hw-kind").value;
      filters.status = main.querySelector("#hw-status").value;
      const shown = items.filter(i => (!filters.assignment || i.assignment === filters.assignment)
        && (!filters.kind || (filters.kind === "scan" ? i.source === "scan" : i.source === "notebook" && i.kind === filters.kind))
        && (filters.status === "all" || (filters.status === "missed" ? ["partial", "incorrect"].includes(statusOf(i)) : statusOf(i) === filters.status)));
      main.querySelector("#hw-count").textContent = `${shown.length} problems shown`;
      const row = i => `<a class="lesson-row" href="#homework/${encodeURIComponent(i.id)}"><div>
        <strong>${esc(i.title)}</strong><small>${i.points ? i.points + " pts · " : ""}${esc(TOPIC_LABEL(i.topic))} · ${i.has_solution ? "Solution posted" : "Solution not posted yet"}</small></div>
        <span class="status">${{new: "Start", ungraded: "Rate it", correct: "Correct", partial: "Partial", incorrect: "Review"}[statusOf(i)]}</span></a>`;
      const groups = [...new Set(shown.map(i => i.assignment))];
      main.querySelector("#hw-list").innerHTML = groups.map(name => {
        const group = shown.filter(i => i.assignment === name);
        const done = group.filter(i => i.attempts.length).length;
        return `<details class="group-list" ${groups.length === 1 ? "open" : ""}><summary><strong>${esc(name)}</strong> <span class="muted">${group.length} problems · ${done} attempted</span></summary>${group.map(row).join("")}</details>`;
      }).join("") || "<p>No problems match these filters.</p>";
    }
    main.querySelectorAll("select").forEach(select => select.addEventListener("change", render));
    render();
  }

  function pageImage(ref, label) {
    return `<a href="/page/${ref.source}/${ref.page}.webp" target="_blank" rel="noopener" aria-label="Open ${esc(label)} at full size">
      <img class="prompt worksheet" loading="lazy" src="/page/${ref.source}/${ref.page}.webp" alt="${esc(label)}"></a>`;
  }

  function solutionHTML(item) {
    if (item.source === "notebook") {
      if (!item.solution) return `<p class="panel">The solution notebook for ${esc(item.assignment)} has not been uploaded yet. Your attempt is saved. Upload it in Course Updates and the solution will appear here automatically.</p>`;
      return `<h3>Posted solution</h3><p class="muted">From the ${esc(item.assignment)} solution notebook (course-provided).</p>
        <div class="notebook-cells">${cellsHTML(item.solution.length ? item.solution : [{type: "markdown", text: "The solution notebook has no new cells for this deliverable; compare against the full notebook in Course Updates."}])}</div>`;
    }
    const pages = item.solution_page ? [item.solution_page] : item.solution_pages || [];
    return pages.length ? `<h3>Solution worksheet</h3>${pages.map((p, n) => pageImage(p, `${item.assignment} solution page ${p.page}`)).join("")}`
      : `<p class="panel">No solution worksheet has been uploaded for ${esc(item.assignment)} yet.</p>`;
  }

  async function item(id) {
    const current = ++requestId;
    main.innerHTML = '<p role="status">Loading problem…</p>';
    const problem = await request("/api/homework/item?id=" + encodeURIComponent(id));
    if (current !== requestId) return;
    const prompt = problem.source === "notebook" ? `<div class="notebook-cells">${cellsHTML(problem.prompt)}</div>`
      : (problem.blank_page ? [problem.blank_page] : problem.blank_pages || []).map(p => pageImage(p, `${problem.assignment} worksheet page ${p.page}`)).join("")
        || "<p>No blank worksheet was provided; review the solution pages.</p>";
    const history = (await request("/api/homework")).find(i => i.id === id)?.attempts || [];
    main.innerHTML = `<p><a href="#homework">All homework problems</a></p><h1>${esc(problem.title)}</h1>
      <p class="muted">${problem.points ? problem.points + " points · " : ""}${problem.source === "scan" ? "Scanned lab worksheet" : problem.kind === "written" ? "Written deliverable" : "Code deliverable"} · <a href="#lesson/${problem.topic}">Lesson: ${esc(getState().topics.find(t => t.id === problem.topic)?.title || TOPIC_LABEL(problem.topic))}</a></p>
      <section class="section problem-prompt" aria-label="Problem">${prompt}</section>
      <form id="hw-attempt"><label for="hw-answer">Your answer</label>
        <p class="muted" id="hw-answer-help">Work it on paper or here. Use $…$ for math. Submitting saves the attempt and unlocks the solution.</p>
        <textarea id="hw-answer" aria-describedby="hw-answer-help" maxlength="20000" required></textarea>
        <div class="bar"><button>Submit and reveal solution</button></div><p role="status" id="hw-status-line"></p></form>
      <div id="hw-solution"></div>
      ${history.length ? `<details><summary>Earlier attempts · ${history.length}</summary>${history.slice().reverse().map(a =>
        `<div class="source"><small>${a.day} · ${a.result}</small>${a.result === "ungraded" ? `<button class="secondary" data-resume="${a.id}">Reveal solution and rate</button>` : ""}</div>`).join("")}</details>` : ""}`;
    const output = main.querySelector("#hw-solution");
    const status = main.querySelector("#hw-status-line");
    async function reveal(attempt) {
      const solved = await request("/api/homework/solution", {item: id, attempt});
      output.innerHTML = `<section class="panel">${solutionHTML(solved)}
        ${solved.solution || solved.solution_page || solved.solution_pages ? `<form id="hw-rate"><label for="hw-rating">How did your answer compare?</label>
        <select id="hw-rating" required><option value="">Choose an assessment</option><option value="correct">Correct</option><option value="partial">Partially correct</option><option value="incorrect">Incorrect</option></select>
        <div class="bar"><button>Save assessment</button></div><p role="status"></p></form>` : ""}
        <p><a href="#homework">Next homework problem</a> · <a href="#lesson/${solved.topic}">Review the lesson</a></p></section>`;
      output.querySelector("#hw-rate")?.addEventListener("submit", async event => {
        event.preventDefault();
        const form = event.currentTarget;
        form.querySelector("button").disabled = true;
        try {
          await request("/api/practice/assess", {id: attempt, result: form.querySelector("select").value});
          await refresh(false);
          form.querySelector('[role="status"]').textContent = "Assessment saved.";
        } catch (error) { form.querySelector('[role="status"]').textContent = error.message; form.querySelector("button").disabled = false; }
      });
      output.scrollIntoView({behavior: "instant", block: "start"});
    }
    main.querySelector("#hw-attempt").addEventListener("submit", async event => {
      event.preventDefault();
      const button = event.currentTarget.querySelector("button");
      button.disabled = true;
      try {
        const {id: attempt} = await request("/api/homework/attempt", {item: id, answer: main.querySelector("#hw-answer").value});
        status.textContent = "Attempt saved.";
        main.querySelector("#hw-answer").disabled = true;
        button.textContent = "Attempt saved";
        await reveal(attempt);
      } catch (error) { status.textContent = error.message; button.disabled = false; }
    });
    main.querySelectorAll("[data-resume]").forEach(button => button.addEventListener("click", () =>
      reveal(Number(button.dataset.resume)).catch(error => status.textContent = error.message)));
  }

  return {list, item};
}
