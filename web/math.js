// Render plain text containing $inline$ or $$display$$ math into safe HTML.
const escapeHTML = value => String(value ?? "").replace(/[&<>"']/g, c => ({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"}[c]));

export function mathHTML(text) {
  return String(text ?? "").split(/(\$\$[^$]+\$\$|\$[^$]+\$)/).map(part => {
    const display = part.startsWith("$$") && part.endsWith("$$") && part.length > 4;
    const inline = !display && part.length > 2 && part.startsWith("$") && part.endsWith("$");
    if ((display || inline) && window.katex) {
      const body = part.slice(display ? 2 : 1, display ? -2 : -1);
      return window.katex.renderToString(body, {displayMode: display, throwOnError: false, trust: false});
    }
    return escapeHTML(part);
  }).join("");
}

// Light notebook-markdown rendering: LaTeX environments, headings, bold, code; HTML tags are dropped.
export function markdownHTML(text) {
  const source = String(text ?? "")
    .replace(/<\/?(font|span|div|center|br|p|b|i|u)[^>]*>/gi, "")
    .replace(/\$\$\s*(\\begin\{[\s\S]*?\\end\{[a-z*]+\})\s*\$\$/g, "$1")
    .replace(/\\begin\{(align\*?|equation\*?|gather\*?)\}([\s\S]*?)\\end\{\1\}/g, (_, env, body) =>
      `$$${env.startsWith("equation") ? body : `\\begin{aligned}${body.replace(/\\(nonumber|notag)/g, "")}\\end{aligned}`}$$`);
  return source.split(/(\$\$[^$]+\$\$|\$[^$\n]+\$)/).map(part => {
    if (/^\$/.test(part) && part.length > 2 && part.endsWith("$")) return mathHTML(part);
    return escapeHTML(part)
      .replace(/^#{1,6}\s*(.+)$/gm, "<strong class=\"md-heading\">$1</strong>")
      .replace(/\*\*([^*]+)\*\*/g, "<strong>$1</strong>")
      .replace(/`([^`]+)`/g, "<code>$1</code>")
      .replace(/^\s*[-*]\s+/gm, "• ")
      .replace(/\n{2,}/g, "<br><br>").replace(/\n/g, "<br>");
  }).join("");
}

export function cellsHTML(cells) {
  return (cells || []).map(cell => cell.type === "code"
    ? `<pre class="notebook-code"><code>${escapeHTML(cell.text)}</code></pre>`
    : `<div class="notebook-md">${markdownHTML(cell.text)}</div>`).join("");
}

export function stepsHTML(steps, heading = "Step-by-step solution") {
  if (!steps?.length) return "";
  return `<section class="solution-steps"><h3>${escapeHTML(heading)}</h3><ol>${steps.map(s => `<li>
    <strong>${mathHTML(s.title)}</strong><div class="step-work">${mathHTML(s.work)}</div>
    ${s.why ? `<p class="step-why"><span>Why:</span> ${mathHTML(s.why)}</p>` : ""}</li>`).join("")}</ol>
    <p class="muted">Step explanations are authored study aids that follow the posted solution; the official PDF remains the authority.</p></section>`;
}
