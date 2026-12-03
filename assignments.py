"""Homework and lab problem bank built deterministically from indexed course files.

* Homework notebooks are split at their "Deliverable Xy (N pts)" headings. The
  prompt is the problem's section header plus the markdown since the previous
  deliverable; the solution is the matching deliverable's cells in the solution
  notebook. Deliverables that ask for a code cell are labeled "code"; the rest
  are "written".
* Written lab worksheets are scanned (no extractable text). Blank and solution
  PDFs with equal page counts are paired page by page; otherwise the whole
  documents are paired.

All content shown is course-provided; nothing here is generated.
"""
import re

ASSIGNMENT_TOPICS = {
    "HW1": "state-space", "HW2": "programs", "HW3": "programs", "HW4": "cftoc", "HW5": "dp", "HW6": "lyapunov",
    "HW7": "mpc", "Lab1": "state-space", "Lab2": "programs", "Lab3": "programs", "Lab4": "norms", "Lab5": "kkt",
    "Lab6": "cftoc", "Lab7": "feedback", "Lab8": "dp", "Lab9": "mpc", "Lab10": "invariance", "Lab11": "mpc",
}
DELIVERABLE = re.compile(r"Deliverable\s*([0-9]+[a-z]?(?:\.[0-9a-z]+)?)\s*\(\s*(\d+)\s*pts?", re.I)


CODE_TASK = re.compile(r"\bImplement\b|\bWrite (?:the )?(?:function|code)|\bWrite `|write (?:two|three|four) functions|\bin `CasADi`|using `CasADi`", re.I)


def assignment_key(name):
    match = re.search(r"(?i)\b(HW|Lab)(\d+)_", name.rsplit("/", 1)[-1])
    suffix = name.lower().rsplit(".", 1)[-1]
    if not match or (match[1].upper() == "HW") != (suffix == "ipynb") or suffix not in {"ipynb", "pdf"}:
        return None
    prefix = "HW" if match[1].upper() == "HW" else "Lab"
    return f"{prefix}{int(match[2])}", "solution" if "solution" in name.lower() else "blank"


def cells(rows):
    result = []
    for label, text in rows:
        kind = re.search(r"\((\w+)\)", label)
        text = re.sub(r"<img[^>]*src=[\"']data:[^>]*>|!\[[^\]]*\]\((?:data|attachment):[^)]*\)", "[Figure: open the original notebook]", text)
        result.append({"type": kind[1] if kind else "markdown", "text": text.strip()})
    return result


def is_section(cell):
    return cell["type"] == "markdown" and re.match(r"#\s", cell["text"]) and not re.match(r"#\s*Assignment", cell["text"], re.I)


def norm(text):
    return " ".join(text.split())


def heading_tag(cell):
    match = DELIVERABLE.search(cell["text"]) if cell["type"] == "markdown" else None
    return match[1] if match else None


def in_group(tag, parent):
    """Exact match, or the parts of a numeric parent deliverable (5 -> 5a, 5b)."""
    return tag == parent or (parent.isdigit() and re.fullmatch(rf"{parent}[a-z]", tag or "") is not None)


def inline_answer(cell):
    """Text written after the deliverable heading inside the same cell."""
    rest = re.split(r"</font>|\n", cell["text"], maxsplit=1)
    return rest[1].strip() if len(rest) > 1 else ""


def solution_cells(solution, tag, blank_texts):
    heads = [(i, heading_tag(c)) for i, c in enumerate(solution) if heading_tag(c)]
    group = [i for i, t in heads if t == tag] or [i for i, t in heads if in_group(t, tag)]
    if not group:
        return None
    start = group[0]
    end = next((i for i, t in heads if i > start and not in_group(t, tag)), len(solution))
    out = []
    for cell in solution[start:end]:
        if heading_tag(cell):
            extra = inline_answer(cell)
            if extra and norm(cell["text"]) not in blank_texts:
                out.append({"type": "markdown", "text": extra})
        elif cell["text"] and norm(cell["text"]) not in blank_texts and "YOUR CODE HERE" not in cell["text"]:
            out.append(cell)
    return out


def notebook_items(assignment, blank_rows, solution_rows):
    blank = cells(blank_rows)
    solution = cells(solution_rows) if solution_rows is not None else None
    blank_texts = {norm(c["text"]) for c in blank}
    heads = [i for i, c in enumerate(blank) if heading_tag(c)]
    all_tags = {heading_tag(blank[i]) for i in heads}
    items, consumed = [], set()
    for n, index in enumerate(heads):
        cell, tag = blank[index], heading_tag(blank[index])
        points = int(DELIVERABLE.search(cell["text"])[2])
        previous = heads[n - 1] + 1 if n else 0
        following = heads[n + 1] if n + 1 < len(heads) else len(blank)
        section = next((c for c in reversed(blank[:index]) if is_section(c)), None)
        before = [c for k, c in enumerate(blank[previous:index], previous)
                  if k not in consumed and c["type"] == "markdown" and c["text"] not in {"", "***"}]
        if section in before:
            before = before[before.index(section) + 1:]
        before = [c for c in before if re.search(r"[A-Za-z0-9]", c["text"])]
        after = []
        # A parent deliverable ("5") covers the parts written below it; so does a heading that
        # precedes its own problem statement (nothing substantive between it and the previous one).
        if tag.isdigit() or not before:
            for k, c in enumerate(blank[index + 1:following], index + 1):
                if is_section(c):
                    break
                label = re.match(r"\W*(?:\textbf\{)?Part\s*\(?([a-z])\)?", c["text"])
                number = re.match(r"\d+", tag)[0]
                if label and not tag.isdigit() and label[1] != tag[-1] and number + label[1] in all_tags:
                    break  # this part has its own deliverable further down
                consumed.add(k)
                if c["type"] == "markdown" and re.search(r"[A-Za-z0-9]", c["text"]):
                    after.append(c)
        prompt = ([section] if section else []) + before + after
        if re.search(r"summary\s*/\s*wrapper|rate your confidence", " ".join(c["text"] for c in prompt), re.I):
            continue  # end-of-homework self-rating, not a course problem
        items.append({"id": f"{assignment}:{tag}", "assignment": assignment, "source": "notebook",
                      "title": f"{assignment} · Deliverable {tag}", "points": points,
                      "kind": "code" if re.search(r"code\s*cell", cell["text"], re.I) or CODE_TASK.search(
                          prompt[-1]["text"][:400] if prompt else "") else "written",
                      "topic": ASSIGNMENT_TOPICS.get(assignment, "programs"), "prompt": prompt,
                      "solution": solution_cells(solution, tag, blank_texts) if solution is not None else None})
    return items


def scan_items(assignment, blank, solution):
    """blank/solution: {"id": source id, "pages": count} or None."""
    topic = ASSIGNMENT_TOPICS.get(assignment, "programs")
    base = {"assignment": assignment, "source": "scan", "kind": "written", "points": None, "topic": topic}
    if blank and solution and blank["pages"] == solution["pages"]:
        return [{**base, "id": f"{assignment}:p{n}", "title": f"{assignment} worksheet · page {n}",
                 "blank_page": {"source": blank["id"], "page": n}, "solution_page": {"source": solution["id"], "page": n}}
                for n in range(1, blank["pages"] + 1)]
    if blank or solution:
        return [{**base, "id": f"{assignment}:all", "title": f"{assignment} worksheet (pages not aligned)",
                 "blank_pages": [{"source": blank["id"], "page": n} for n in range(1, blank["pages"] + 1)] if blank else [],
                 "solution_pages": [{"source": solution["id"], "page": n} for n in range(1, solution["pages"] + 1)] if solution else None}]
    return []


SOLUTION_KEYS = {"solution", "solution_page", "solution_pages"}


def public(item):
    return {k: v for k, v in item.items() if k not in SOLUTION_KEYS} | {
        "has_solution": any(item.get(k) for k in SOLUTION_KEYS)}
