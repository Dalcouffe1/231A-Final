import {markdownHTML} from "/math.js";

export function tutorPage({main, request, esc, getState}) {
  const history = [];
  return async function render() {
    main.innerHTML = '<p role="status">Checking the tutor…</p>';
    const status = await request("/api/tutor/status");
    const topics = getState().topics;
    main.innerHTML = `<h1>AI tutor</h1>
      <p class="muted">Optional. Answers cite indexed course excerpts as [S1], [S2]; anything not supported by them is labeled a general explanation. It gives hints before full solutions.</p>
      ${status.available ? "" : `<section class="panel"><h2>Tutor not configured</h2><p>${esc(status.reason)}</p>
        <p class="muted">Everything else in the app works without it.</p></section>`}
      <div id="tutor-log" class="tutor-log" aria-live="polite">${history.map(turn).join("")}</div>
      <form id="tutor-form" ${status.available ? "" : "hidden"}>
        <label for="tutor-topic">Topic (optional)</label><select id="tutor-topic"><option value="">Any topic</option>
          ${topics.map(t => `<option value="${t.id}">${esc(t.title)}</option>`).join("")}</select>
        <label for="tutor-question">Your question or your work so far</label>
        <textarea id="tutor-question" maxlength="4000" required ${status.available ? "" : "disabled"}></textarea>
        <div class="bar"><button ${status.available ? "" : "disabled"}>Ask</button></div><p role="status" id="tutor-status"></p>
      </form>`;
    function turn(t) {
      return t.role === "user" ? `<div class="tutor-turn user"><small>You</small><p>${esc(t.content)}</p></div>`
        : `<div class="tutor-turn"><small>Tutor · AI-generated</small><div class="notebook-md">${markdownHTML(t.content)}</div>
          ${t.sources?.length ? `<details><summary>Course excerpts used</summary><ul>${t.sources.map(s =>
            `<li>[S${s.n}] <a href="/source/${s.id}" target="_blank" rel="noopener">${esc(s.name)}</a> · ${esc(s.label)}</li>`).join("")}</ul></details>` : ""}</div>`;
    }
    if (!status.available) return;
    main.querySelector("#tutor-form").addEventListener("submit", async event => {
      event.preventDefault();
      const form = event.currentTarget, button = form.querySelector("button"), question = form.querySelector("textarea").value;
      button.disabled = true;
      form.querySelector("#tutor-status").textContent = "Thinking…";
      try {
        const result = await request("/api/tutor", {question, topic: form.querySelector("#tutor-topic").value,
          history: history.map(({role, content}) => ({role, content}))});
        history.push({role: "user", content: question}, {role: "assistant", content: result.answer, sources: result.sources});
        main.querySelector("#tutor-log").innerHTML = history.map(turn).join("");
        form.querySelector("textarea").value = "";
        form.querySelector("#tutor-status").textContent = "";
      } catch (error) { form.querySelector("#tutor-status").textContent = error.message; }
      button.disabled = false;
    });
  };
}
