# Advanced Controls study workspace

A local Windows app for UC Berkeley ME C231A / EE C220B. SQLite stores original course documents, their searchable text, and your midterm attempts. Studying and importing course files work without an API key. Video playback uses external sites.

## First-time setup (cloning from GitHub)

Everything runs on your own computer, and your progress (attempts, mastery, XP, streaks) is saved only in your copy's `data/` folder. Nobody else can see it, and it never goes back to GitHub.

1. **Install Python 3.10 or newer** from [python.org](https://www.python.org/downloads/). On Windows, tick "Add python.exe to PATH" during install.
2. **Get the code:** `git clone https://github.com/Dalcouffe1/231A-Final.git`, or use Code → Download ZIP on GitHub and unzip it.
3. **Install the packages** from a terminal in that folder:

   ```powershell
   python -m venv .venv
   .\.venv\Scripts\python.exe -m pip install -r requirements.txt
   ```

   On Mac/Linux: `python3 -m venv .venv && .venv/bin/pip install -r requirements.txt`.
4. **Start it.** On Windows, double-click `Start Study App.bat`. On Mac/Linux, run `.venv/bin/python server.py` and open <http://127.0.0.1:18765/>.
5. **Import the course files (once).** The repository doesn't include the professor's course materials. Download the course files export (`.zip`) from bCourses, then upload it in the app under **Course Updates**. Indexing takes a few minutes. Until you do this, the questions, lessons, variations and videos work, but the scanned midterm pages, homework problems, lab worksheets, search and parts of the mock final are empty.

The optional AI tutor needs your own Anthropic API key (see below). The Desktop shortcut mentioned under "Start it" isn't created for you; use the `.bat` file instead.

## Start it

**Double-click `Start Study App.bat`** in this folder, or the **Advanced Controls Study** shortcut on your Desktop. It starts the server in a minimized window (or reuses one that is already running) and opens the app in your browser. Close the minimized Python window to stop it.

## Run from PowerShell

Open PowerShell in this folder and run:

```powershell
.\start.ps1
```

Open [the study workspace](http://127.0.0.1:18765/) in Chrome or Edge. Keep the PowerShell session open while studying. The archive is already indexed in this workspace. To index it on a new installation, pass `-Archive 'C:/path/to/course_files_export.zip'` or upload it through **Course Updates**. If port 18765 is occupied, pass `-Port 18767` and open that port instead.

The launcher first checks for a project virtual environment, then the bundled Codex runtime and finally the system Python. To install dependencies on a machine with ordinary Python:

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe server.py
```

If script execution is restricted, run `server.py` directly with the intended Python executable as above. The supplied workspace was developed with the bundled Codex runtime.

## What you can use

Added November 30 (see STATUS.md for the audit):

- **Problem variations for all ten midterm questions** with new numbers, auto-grading and a worked solution, plus **step-by-step solutions** (with the reason for each step) in Learn mode for every original question.
- **Homework problems** (Practice → Homework problems): 54 written deliverables from HW1–HW7, split out of the notebooks, with the posted solution cells revealed after you submit an attempt. Code deliverables and the scanned lab worksheets (paired page by page with their solutions) are available as filters. HW6/HW7 solutions appear automatically once those notebooks are uploaded.
- **Cumulative mock final** in Practice Exams: four of your highest-priority original midterm questions plus eight authored questions (DP, batch QP, Riccati/DARE, recursive feasibility, invariant sets, terminal design, Lyapunov, LP duality) with worked solutions and rubrics. Authored questions are labeled as not professor material.
- **Lyapunov stability and the MPC stability theorem** lesson, and page references into the new 11/17 annotated MPC lecture.
- **Video Library** grew to 88 links (77 newly verified against YouTube's own records); the catalog lives in `videos.json`.
- **Optional AI tutor** (Resources → AI tutor). Off unless you `pip install anthropic` and set `ANTHROPIC_API_KEY` before starting; usage is billed to that key. It cites course excerpts and gives hints before full solutions.
- **Dark theme by default**; Switch theme toggles to light.
- **Countdown to the final** (Dec 16, 3:00 PM Pacific) in the top bar of every page.
- **Shorter pages**: Video Library, Homework problems, Practice Bank and the Course Updates inventory are grouped into collapsible sections; the cheat-sheet editor shows one page at a time.
- **Ready-made cheat sheet**: version 6 in Cheat Sheet (source text in `cheatsheet_content.py`), exported as `ME_C231A_cheat_sheet.pdf` — 4 Letter pages, 9.6 pt, checked for overflow. Edit it in the app and save new versions; lines starting with `## ` print as section headings.

- **Today** uses the selected Guided study design: one recommended next task, a short study queue, course progress and daily quests. **Learn**, **Practice**, **Resources** and **Exam prep** keep the full toolset within grouped navigation.
- **Your study journey** tracks XP, levels, six achievements and a study streak from saved work. First lesson reviews earn 25 XP. Assessed original-question attempts and generated practice earn XP with daily caps, and completing all three daily quests adds 40 XP. Every 200 XP earns a level. Existing saved work counts, while undated older lesson reviews do not create activity dates. Rewards are included in database backups. Mastery still requires independent correct work on two separate days.
- **Midterm Mastery** shows all ten original questions as excerpts from the posted solution PDF, preserving figures, symbols, and subparts. Independent and retention attempts reveal the solution after submission. Guided mode adds two staged hints. Learn mode opens the solution directly. Written assessment is self-scored against the official source. Two independent correct days are required for mastery.
- **Euler stability variations** provide five cycling parameter sets, check fractions and decimals against analytic cutoffs, and store results separately from original-question mastery.
- **Curriculum** contains 24 topic entries across four modules, including 22 authored study lessons with objectives, prerequisites, formulas, examples and notes. Robust MPC and learning MPC await further course review. KaTeX and its fonts are served locally.
- **Practice Bank** combines the original exam links with ten generated problem families. It supports fractions, numerical tolerances, matrix entries, conceptual choices and proof rubrics. Generated attempts stay separate from original midterm mastery.
- **Exam Intelligence** saves source-dated announcements for review before applying their study implications. Conflicting repeat claims or topic emphases require an explicit replacement approval. **Study Planner** respects your available days and daily minutes and considers due reviews, approved emphasis and new sources.
- **Course Updates** accepts PDF, Jupyter, PowerPoint, Word, Markdown, text, images and ZIP. Image text awaits visual review. The page and cell index can be downloaded as CSV. Search prioritizes annotated slides. Revised source versions can be archived and restored. When a basename matches more than one source, select the intended original in the replacement field.
- **Practice Exams** uses the ten original midterm problems for full 180-minute sessions, five-question priority sessions and three-question quizzes. Answers, flags, elapsed time and the deadline persist. Answers lock after submission or expiry. Scores use self-assessment and remain separate from independently practiced mastery.
- **Cheat Sheet** saves editable versions of exactly four pages. Add lesson formulas, use dollar-delimited LaTeX, inspect the print preview and choose “Save as PDF” in the browser print dialog. Use Letter paper at 100% scale with browser headers and footers off. Oversized content or formulas block export until corrected.
- **Control Lab** includes matrix-based modeling and finite-horizon LQR, a two-dimensional LP, grid dynamic programming and MPC, and scalar reachable, controllable and invariant intervals. The grid models use 0.25 state and input increments and explain their domain.
- **Video Library** includes twelve verified links, topic and difficulty information, search, module filters, bookmarks, watched status, and personal notes. It uses a curated catalog.

## Back up and restore

Use **Course Updates → Backup and restore** to download the SQLite database. It includes sources and all study records stored by the server. Restore it with the same panel. The app validates the backup and retains the previous database under `data/backups`. Browser theme and video notes have a separate JSON export and restore control in that panel. To make a manual folder backup instead, stop the server before copying `data`.

Restore invalidates previously opened exam tabs. Reload those tabs to continue against the restored database.

## Continuing development

[PLAN.md](PLAN.md) records the build sequence. [STATUS.md](STATUS.md) documents the archive, mathematical checks, verification, and unfinished requirements. Run the Python tests with `python -m unittest -v`. The Playwright end-to-end test takes the archive path as its argument and uses an isolated temporary directory and a free local test port. It needs Playwright and a reachable local browser. Set `STUDY_PYTHON` and `STUDY_BROWSER` to the desired executables if needed.
