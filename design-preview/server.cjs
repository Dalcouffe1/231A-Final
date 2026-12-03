const http = require("node:http");
const path = require("node:path");
const {readFile} = require("node:fs/promises");

const root = __dirname;
const workspace = path.dirname(root);
const port = Number(process.env.DESIGN_PORT || 18768);
const types = {
  ".html": "text/html; charset=utf-8", ".css": "text/css; charset=utf-8",
  ".js": "text/javascript; charset=utf-8", ".json": "application/json",
  ".png": "image/png", ".jpg": "image/jpeg", ".ttf": "font/ttf",
  ".woff2": "font/woff2"
};

http.createServer(async (request, response) => {
  try {
    const url = new URL(request.url, "http://127.0.0.1:" + port);
    if (request.method !== "GET") {
      response.writeHead(405); response.end(); return;
    }
    if (url.pathname === "/course") {
      const upstream = await fetch("http://127.0.0.1:18765/api/state", {signal: AbortSignal.timeout(4000)});
      if (!upstream.ok) throw Error("Course data is temporarily unavailable.");
      const course = await upstream.json();
      const catalog=JSON.parse(await readFile(path.join(root,"catalog.json"),"utf8"));
      const safe = {
        today: course.today, topics: course.topics.map(topic=>({...topic,...catalog[topic.id]})), sources: course.sources,
        questions: course.questions.map(q => ({
          id: q.id, title: q.title, points: q.points, mastered: q.mastered,
          attempts: q.history.length, prompts: q.prompts, pages: q.pages
        }))
      };
      response.writeHead(200, {"Content-Type": "application/json", "Cache-Control":"no-store"});
      response.end(JSON.stringify(safe)); return;
    }
    let file;
    if (url.pathname === "/") file = path.join(root, "index.html");
    else if (/^\/(preview\.(css|js)|research\.json|fonts\/[a-z0-9-]+\.ttf|previews\/[a-c]\.png)$/.test(url.pathname)) {
      file = path.join(root, url.pathname.slice(1));
    } else if (/^\/vendor\/(katex\.min\.(css|js)|fonts\/[A-Za-z0-9_-]+\.woff2)$/.test(url.pathname)) {
      file = path.join(workspace, "web", url.pathname.slice(1));
    } else if (/^\/prompt\/(?:10|[1-9])-\d+\.webp$/.test(url.pathname)) {
      file = path.join(workspace, "data", "prompts", path.basename(url.pathname));
    } else {
      response.writeHead(404); response.end("Preview page not found."); return;
    }
    const body = await readFile(file);
    response.writeHead(200, {
      "Content-Type": path.extname(file)===".webp"?"image/webp":types[path.extname(file)] || "application/octet-stream",
      "Content-Length": body.length, "Cache-Control":"no-cache",
      "X-Content-Type-Options":"nosniff",
      "Content-Security-Policy":"default-src 'self'; style-src 'self' 'unsafe-inline'; object-src 'none'; frame-ancestors 'none'"
    });
    response.end(body);
  } catch (error) {
    response.writeHead(503, {"Content-Type":"text/plain"});
    response.end("Preview could not load. " + error.message);
  }
}).listen(port, "127.0.0.1", () => console.log("Design comparison: http://127.0.0.1:" + port + "/"));
