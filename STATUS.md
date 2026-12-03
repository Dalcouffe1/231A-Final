# Implementation and verification

## November 30 audit and completion pass (Claude)

Audited the Codex build against the master prompt. Starting state: 36 passing tests, a working app, and an honest "Remaining work" list. Gaps found and what was done:

| Gap | Resolution |
|---|---|
| Updated archive had 8 unindexed files (annotated MPC 11/17, HW5 solution, HW6, HW7, Lab 10 solution PDF, Lab 11) | Imported through the app's own incremental pipeline (hash dedupe; 67 → 75 sources). DB snapshot first: `data/backups/before-november-30-update.sqlite`. |
| Mode 4 "problem variations" existed only for Q1 | `mastery.py`: deterministic variation generators for all 10 questions (numeric, matrix, choice). `test_mastery.py` re-derives every answer by an independent method (eigenvalue scans, grid search, brute force, fine ODE integration, batch least squares). Variant 0 of Q10 reproduces the original 60/58. |
| "Learn the solution" was a one-paragraph summary | Step-by-step solutions with a "why" for each step, checked against the posted PDF pages 2–12 by reading the rendered pages. |
| Homework problems not usable as practice | `assignments.py`: notebooks split at "Deliverable Xy (N pts)"; solution = new cells in the solution notebook (diff against the blank). Handles parent deliverables, heading-first layouts, inline answers and tag mismatches seen in the real notebooks; drops the end-of-homework self-rating. 54 written + code deliverables; scanned labs paired page-by-page (blank and solution page counts match for every written lab). Attempts are stored as practice attempts (`hw:` prefix) so they feed topic weakness. |
| Mock exams used only the 74-point midterm bank | `finals.py`: 8 authored cumulative questions (68 pts) on untested topics; "final" exam mode = 4 priority originals + 8 authored. Solutions/rubrics hidden until submission; backup/restore validation updated. `test_finals.py` checks every number independently. |
| New lecture content not in curriculum | Added the Lyapunov / MPC stability theorem topic and page references (MPC 11/17 pp. 4–129) for MPC, feasibility, reachability, invariance; topic index version bumped so existing sources re-index. Robust and learning MPC still have no dedicated lecture and stay "awaiting". |
| Video library: 12 links | 77 more videos, each checked against YouTube oEmbed (exact title/channel); a sample re-verified independently. Catalog moved to `videos.json`. Durations come from YouTube listings; no timestamps claimed. |
| No AI tutor | `tutor.py`: optional, server-side key, keyword retrieval over indexed passages, cites [S#], hints first, labels non-course explanations; server-side refusal fallback enabled. Disabled cleanly without the SDK/key. |
| Startup required PowerShell | `Start Study App.bat` + Desktop shortcut; `start.ps1 -Open` reuses a running server and opens the browser. |
| Requested: dark theme | Dark is now the default; Impeccable flagged a tinted shadow and 11px text under dark, both fixed. |

Verification: 75 unit tests pass (`python -m unittest`). In-app browser checks on an isolated copy of the database: variations, step solutions, homework attempt → solution → rating, scanned lab pages, mock final (timer, authored questions, hidden solutions), tutor-disabled state, Video Library, mobile width 375 px with no horizontal overflow. Impeccable 0.1.5 detector: `web/` clean; live pages clean except a stylistic gray-on-color note on the existing highlight color (measured contrast ≈ 9:1) and a false-positive occlusion on a collapsed `<details>`. The legacy Playwright script (`browser-check.cjs`) was updated for the dark default but not run: Playwright is not installed here.

Still open: a formal diagnostic assessment step in the planner; OCR of image-only scans (labs and the practice-midterm solutions are shown as page images instead); robust/learning MPC lessons (awaiting lectures); written answers remain self-assessed; the tutor has not been exercised against the live API (no key in this environment).

## Guided study and rewards · November 18

Implemented the user's selected prototype 1 in the main application: local fonts, blue/light and navy/dark themes, grouped navigation, recommended next task, study queue, progress and expandable curriculum. Added XP, 200-XP levels, three daily quests with a completion bonus, six achievements, activity history and a gentle study streak. Rewards use saved study records and remain separate from mastery. Daily review events survive database backups. Repeated saves do not repeat first-review XP.

Verification: 36 Python tests passed, authored JavaScript syntax checks passed, and browser checks passed every destination at six widths with both themes and isolated study mutations. Verified XP caps, quest completion, achievements, reload persistence, backup restoration and future-date handling. The extension-element layout regression passed. The print output remains exactly four pages. Independent review's future-date issue was fixed with a regression test; lesson-save navigation timing was also corrected. UI screenshots and print output are under `data/guided-review`.

## Course corpus

The provided archive contains 67 regular files across five folders. All 47 PDFs and 20 notebooks are stored in the SQLite index with source SHA-256 hashes. The index contains 2,100 page and cell entries. Of those, 273 contain no extractable text. Their original bytes are available through Course Updates for manual inspection. No exact duplicates were found. Annotated and blank editions are separate source records, and annotated results rank first in text search. Embedded notebook image outputs remain in the original notebooks.

The October 22 exam and its solutions are combined in `Midterm/ME_C231A_Midterm_F26.pdf` (12 pages). The older practice solution is a separate 13-page PDF whose pages produced no searchable text. HW1–HW4 each have solution notebooks. HW5 has a blank notebook. Lab 9 has a vehicle-bike solution and an MPC-versus-DP notebook, with no separately named blank written handout.

| Topic | Source and location |
|---|---|
| Modeling and discretization | Fall midterm pp. 2–4. Modeling lectures and HW1 appear in the source inventory. |
| Norms, programs, KKT, duality | Fall midterm pp. 5–9. Six optimization lecture files and HW2–HW3 appear in the inventory. |
| CFTOC and feedback | Fall midterm pp. 10–12. HW4 covers CFTOC. HW5 covers DP. |
| Riccati | Annotated `ME231A_F26_Optimal Control all lectures.pdf` pp. 2, 17 and annotated `ME231A_F26_MPC_all_slides.pdf` p. 110, based on indexed occurrences. |
| Recursive feasibility | Annotated `ME231A_F26_MPC_all_slides.pdf` pp. 53, 55–56, based on indexed occurrences. |
| Controllable and invariant sets | Annotated MPC pp. 33, 41, 54, 87 and the Lab 10 invariance material. |
| Robust and learning MPC | Robust MPC appears on annotated MPC p. 9. Learning MPC appears on annotated Optimal Control Lecture 1 p. 88. These search matches need visual review before treating them as full lessons. |

The Source Inventory is exhaustive, and the searchable index is at page or cell granularity. The Curriculum now has 24 topic groups and a keyword-based topic-to-page map. A downloadable CSV includes source hashes, active versions, labels, text lengths, topic matches and reviewed-reference flags. A complete visual audit of the non-midterm scans and a worked-example register remain open.

## Math and source checks

- Inspected all 18 rendered question excerpts after widening the crops. They preserve the original notation and the figures for Q3 and Q8. The official solution buttons open the original PDF pages. Some questions share a page, so a solution PDF may show neighboring work.
- Checked Q1 by intersecting the two strict eigenvalue intervals. The generated Euler practice uses the same unit-disk test, with five parameter sets and a separate attempt mode. Tests cover fractions, tolerance, and invalid fractions.
- Checked Q2 by solving both fixed relations, Q3 by exact held-input discretization, and Q4 using the first diamond-square contact and affine epigraph bounds.
- Checked Q5 by precomputing distances and selecting one binary site. Checked Q6 by positive-semidefinite Hessians and the four KKT conditions.
- For Q7, the explanation preserves the official recommendation and adds a distinction about nonunique multipliers. A positive multiplier from one dual solution alone cannot guarantee strict improvement after relaxing one of two duplicate binding constraints.
- For Q8, plot matching comes from the official answer. Verified the input and rate bounds and explained the role of the weights. Q9 follows from feasibility of the truncated sequence under the shorter program. Q10 recomputes the disturbed state and realized costs, 60 and 58.

## Test and interface results

- Python unittest suite passed all 28 tests. Node syntax checks passed for all authored UI modules and the browser verification script.
- Chrome Playwright end-to-end checks passed at 1440 and 390 pixels with the complete archive. Checks include original midterm workflows, lesson math and notes after reload, announcement activation, planner, exam autosave and recent edits during page navigation, submission locking, four-page PDF output, oversized formula rejection, all six simulators through their Run buttons, generated practice and its next variation, upload/search and dark mode.
- Reviewed desktop and mobile screenshots. Mobile question excerpts now open at original resolution and include a separate plain-text reading aid. The figure-based questions still require viewing the original plots.
- Impeccable 4.3.1 engine 0.1.5 initially reported six typography and palette warnings. The confirmation detector returned an empty finding list for `web`. This check covers the features implemented so far.

## November 18 implementation

- Added 22 authored lessons plus two pending course-review topics. Reviewed references use known source hashes, so a revised upload cannot inherit verified status by reusing a filename. Course-provided solutions and authored explanations retain separate labels.
- Announcements record evidence, date, interpretation and activation order. Repeat claims and topic implications are aggregated independently. Speculation stays outside the planner's exam priorities. Conflicting claims require explicit approval.
- Source revisions preserve history and can be archived or restored. A direct file upload can match a unique archived basename, and ambiguous originals can be selected explicitly. Lesson review records retain their earlier source IDs and identify new source files.
- Added ten analytically specified practice families with five numerical parameter sets where applicable. Scalar answers accept fractions and use a relative tolerance of 10⁻⁶. Matrix answers use numeric tolerances. Proof work has explicit rubrics and self-assessment.
- Added midterm-based timed exam modes with server deadlines, flags, saved answers, time per question and entered scores. The 180-minute setting rehearses the exam time budget using the existing 74-point bank. A broader mock-final bank is still needed.
- Added four-page editable notes with formula suggestions, saved versions, local KaTeX rendering and browser PDF printing. Inspected a generated four-page Letter PDF and tested rejection of a formula wider than one column.
- Added backup download and restore using file streaming and atomic row replacement into the trusted schema. Invalid JSON, broken foreign keys or changed source hashes reject the restore. A previous database snapshot is retained. The initial release database can be restored and migrated. Browser study data has a separate JSON backup.

## Numerical verification

Forward Euler uses I+hA and hB. ZOH uses a block matrix exponential computed by scaling, a convergent Taylor series and squaring. The double-integrator reference yields A_d = [[1,h],[0,1]] and B_d = [[h²/2],[h]]. Its one-second constant-input trajectory matches the analytic solution.

Finite-horizon LQR uses backward Riccati recursion with symmetric positive-semidefinite Q and P and positive R. The scalar midterm case returns controls −3 and −1 from x₀=5 over two steps, states 5,2,1 and cost 40. The trajectory cost matches x₀ᵀP₀x₀.

The DP and MPC explorers use the scalar integrator on a 0.25 lattice with bounded states and controls. Bellman minimization is exhaustive over the finite action set. Tests verify terminal-zero feasibility from 2 in two steps with inputs −1,−1, and infeasibility from 3 under the same settings. A disturbance can make the next state infeasible and is displayed accordingly.

The LP playground clips a box with one half-plane and evaluates its vertices. Reachable and predecessor intervals are computed analytically for a scalar system, with robust predecessor tightening when a disturbance radius is positive. Invariant iterations may converge asymptotically and show the chosen finite iteration count.

## Review findings and corrections

A fresh review identified simulator input-step mismatches, pending exam saves on page leave, out-of-order saves, stale exam tabs after restore, announcement field replacement and approval ordering, malformed backup contents, a cumulative-backup size limit, a source-basename versioning case, same-fragment practice navigation and column-wide PDF formula overflow. The corresponding fixes were verified with targeted tests and browser checks. Exam field timestamps reject earlier arriving edits, and restore epochs reject mutations from stale tabs.

## Remaining work

The full specification remains open. Remaining work includes detailed course verification for robust and learning MPC, visual review and OCR of image-only material, deeper course-worked examples and subtopic coverage, a broader cumulative mock-final problem bank, richer scheduling and initial diagnostics, automatic online video discovery beyond the twelve cached links, and the optional source-grounded AI tutor. The current topic classification and announcement implications use deterministic matching and explicit user-reviewed fields. The constrained MPC and DP models use a scalar grid. Written proofs and original exam responses use self-assessment. The app has been tested as a local single-user tool. Backend regressions cover independent question edits, reordered saves and stale exam identities after a restore.

The updated app was started as a background Windows process on port 18765 and verified again from a separate process. The live library contains 67 files and 24 topic groups. An update snapshot is saved under `data/backups/before-november-18-update.sqlite`. The launcher discovers the installed bundled Python through Windows package metadata.
