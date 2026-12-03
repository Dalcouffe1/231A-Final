# Study interface benchmark

Reviewed November 18, 2026. This comparison covers 50 distinct public learning websites, product previews, catalogs and official help pages. Access limits are recorded per entry. The proposed design adaptations are judgments for the Advanced Controls app.

## Comparison with the current app

The current interface has verified-source access, mathematical rendering, persistent study state and useful course coverage. Its eleven equally weighted global links, large headings and repeated page-level navigation increase the effort required to choose a task and keep source, explanation and working space together.

## Proposed directions

1. Guided study gives one next action priority, groups navigation and keeps a short queue visible.
2. Focus desk places the original prompt, working draft and relevant source tools together.
3. Course atlas uses the four course modules as navigable lanes and shows the selected topic in context.

## Reviewed websites

### 1. Khan Academy

Reviewed surface — Official algebra course catalog (search-indexed public page).

Observed. The official indexed course lists numbered units and a total skill count before the unit titles.

Application to this course. Group the eleven navigation choices into numbered control-topic units with a compact skill count.

Current gap. Equal sidebar links do not expose a unit hierarchy or scope at a glance.

Access note. Direct math and algebra URLs returned no readable body; observation is limited to the official search-indexed catalog, not a live lesson.

[Official source](https://www.khanacademy.org/math/algebra-home?t=classes)

### 2. Brilliant

Reviewed surface — Public homepage topic selector.

Observed. The topic area presents buttons for Foundations, Algebra and Calculus, then expandable additional-topic buttons.

Application to this course. Use topic-family selectors with a compact expandable list of prerequisites.

Current gap. The flat navigation gives each topic the same persistent visual weight.

Access note. Courses URL exposed only a Topics heading; homepage was readable. No signed-in tutor session inspected.

[Official source](https://brilliant.org/)

### 3. Quizlet

Reviewed surface — Official Flashcards web-mode instructions.

Observed. The web instructions expose card flipping, previous/next arrows and optional Still learning versus Know sorting.

Application to this course. Give theorem recall one card, a reveal action, and a two-way confidence sort.

Current gap. Local progress does not by itself distinguish recalled material from material still being learned.

Access note. Feature page returned 403; official help documents interaction, not a personally tested study session.

[Official source](https://help.quizlet.com/hc/en-ca/articles/360030988091-Studying-with-Flashcards)

### 4. AnkiWeb / Anki

Reviewed surface — Official study manual with deck and overview screenshots.

Observed. The documented deck list shows New, Learn and Due counts; a selected deck overview has a Study Now action.

Application to this course. Add a review queue with separate new, learning and due counts and one clear start action.

Current gap. Completion progress does not explain which previously studied items need another attempt today.

Access note. AnkiWeb about required JavaScript. Official desktop manual used as disclosed fallback; this is not a claim about authenticated AnkiWeb layout.

[Official source](https://docs.ankiweb.net/manual/studying)

### 5. RemNote

Reviewed surface — Public material-upload landing interface.

Observed. The upload area accepts a dropped PDF or pasted YouTube/PDF/website link and places Flashcards, Practice Quizzes, Summary and Mastery Tracking together.

Application to this course. Place source ingestion beside the study modes generated from that source.

Current gap. Upload and practice can feel like separate destinations without a source-to-output relationship.

Access note. Public landing page inspected; no generated study set or authenticated workspace inspected.

[Official source](https://www.remnote.com/)

### 6. Knowt

Reviewed surface — Public upload and output selector.

Observed. The upload area labels PDF, images, video, PowerPoint and live recording and shows Notebook, Flashcards and Exam Predictor & Path outputs.

Application to this course. Label supported source formats and show what each uploaded exam or lecture can become.

Current gap. A generic upload flow can obscure supported materials and the next useful study action.

Access note. Public landing interface; generated outputs were not created or verified.

[Official source](https://knowt.com/)

### 7. StudySmarter

Reviewed surface — Public topic-entry demo.

Observed. The entry panel combines a topic prompt, Upload a PDF/Paste notes/Record a lecture choices, and example-topic buttons.

Application to this course. Offer example starting prompts such as controllability, LQR and observer design alongside source import.

Current gap. The overview begins with lesson navigation instead of an explicit starting prompt or quick diagnostic.

Access note. Public demo text/interface inspected; opening the finished study set requires signup.

[Official source](https://www.studysmarter.co.uk/)

### 8. CK-12

Reviewed surface — Official quiz/practice report guide.

Observed. The guide specifies latest-attempt percentage beside an attempt-history graph, with skipped questions and time below it.

Application to this course. Give original-midterm practice an attempt summary with accuracy, skipped items, time and a retry action.

Current gap. A single completion value hides whether performance improved between exam attempts.

Access note. Student and FlexBook URLs were JavaScript-only; official help layout description used, not an authenticated report.

[Official source](https://help.ck12.org/hc/en-us/articles/202534394-How-to-Access-Reports)

### 9. StudyFetch

Reviewed surface — Public feature navigation.

Observed. Feature navigation is divided into Organize, Learn, Practice & Test, and Customize groups.

Application to this course. Reduce the eleven equally weighted links to Learn, Practice and Review groups with secondary links beneath.

Current gap. The sidebar does not distinguish planning, instruction and assessment tasks.

Access note. Public navigation and feature tabs inspected; no authenticated study plan inspected.

[Official source](https://www.studyfetch.com/)

### 10. Gizmo

Reviewed surface — Public homepage navigation.

Observed. Explore collects source-to-study links such as PDF to Flashcards, Notes to Flashcards and YouTube to Flashcards while Start learning remains a separate primary action.

Application to this course. Name tools by source and result, such as Midterm to practice set, while retaining one Start review action.

Current gap. Equal topic links and utility links do not communicate a single primary study action.

Access note. Public homepage inspected; quiz gameplay remained behind the app link.

[Official source](https://gizmo.ai/)

### 11. Memrise

Reviewed surface — Public interactive-method demonstration.

Observed. A repeated phrase is presented in three numbered stages: Hear it, Learn it, and Copy it, with an example answer list in the middle stage.

Application to this course. Structure a control concept as Observe response, Predict behavior and Derive result using one consistent example.

Current gap. Lesson rows alone do not communicate a repeatable learning sequence within each concept.

Access note. Public demonstration inspected; microphone and logged-in learning were not exercised.

[Official source](https://www.memrise.com/)

### 12. Duolingo

Reviewed surface — Official product-design article with before/after screenshots.

Observed. The illustrated path groups circular levels into units and mixes practice with new lessons rather than keeping review in a separate skill tree.

Application to this course. Offer a recommended exam-prep sequence that interleaves new concepts with short review steps.

Current gap. The current sidebar makes the learner choose among eleven equal destinations without a recommended sequence.

Access note. Homepage had no readable body. Official 2022 design article inspected; historical reference, not verification of the current logged-in product.

[Official source](https://blog.duolingo.com/new-duolingo-home-screen-design/)

### 13. Busuu

Reviewed surface — Public homepage feature panels.

Observed. Separate panels pair labels with product images for exercise correction, checkpoint assessment, video flashcards and study plan.

Application to this course. Distinguish checkpoints from ordinary lessons with an assessment label and a next-step outcome.

Current gap. Lesson and practice rows can appear structurally similar despite different purposes.

Access note. Public feature imagery labels and page structure inspected; no private assessment opened.

[Official source](https://www.busuu.com/)

### 14. Babbel

Reviewed surface — Official getting-started guide with interface illustrations.

Observed. The documented main view promotes a first lesson with Start Lesson while Practice/Explore houses supplemental tools.

Application to this course. Promote Continue lesson in the overview and collect optional reference tools under one secondary area.

Current gap. Persistent equal-weight destinations dilute the immediate continue action.

Access note. Homepage had a redirect loop; official help guide used. Documented workflow, not a signed-in dashboard test.

[Official source](https://support.babbel.com/hc/en-us/articles/360037561672-Getting-started)

### 15. LingQ

Reviewed surface — Public content-library preview.

Observed. The content preview groups material into Entertainment, Culture, News, Lifestyle and Science with per-category lesson counts.

Application to this course. Group references by purpose such as derivations, examples and original exam sources and display item counts.

Current gap. A flat source list makes it harder to estimate what is available before opening a category.

Access note. Public homepage library preview inspected; no account library or reading session inspected.

[Official source](https://www.lingq.com/en/)

### 16. Coursera

Reviewed surface — Public course-discovery homepage.

Observed. A What do you want to learn search field sits above separate New and popular and Explore categories sections.

Application to this course. Add search above topic rows and separate Continue studying from Browse topics.

Current gap. The current static topic list has no direct find-by-concept entry point.

Access note. Public discovery homepage inspected; authenticated course-player behavior not evaluated.

[Official source](https://www.coursera.org/)

### 17. edX

Reviewed surface — Public top-course catalog.

Observed. Explore top courses has subject buttons, with course entries showing institution and credential type.

Application to this course. Use subject filters and compact metadata such as source, difficulty and practice type on each study row.

Current gap. Rows communicate titles more readily than the source and type of the learning activity.

Access note. Public catalog inspected; enrolled learning interface not evaluated.

[Official source](https://www.edx.org/)

### 18. MIT OpenCourseWare

Reviewed surface — Public Dynamic Systems and Control course.

Observed. Browse Course Material separates Syllabus, Calendar, Readings, Open Textbook, Lecture Notes, Assignments and Exams, with a Download Course action.

Application to this course. Separate original source materials from guided lessons and practice while keeping a clear source download action.

Current gap. The app can better expose provenance and resource type beside its integrated lessons.

Access note. Public graduate-controls course inspected; resources are openly organized without an account.

[Official source](https://ocw.mit.edu/courses/6-241j-dynamic-systems-and-control-spring-2011/)

### 19. MIT Open Learning Library

Reviewed surface — Public searchable course catalog.

Observed. Search Courses is paired with department checkboxes and a list that includes course codes and instructors.

Application to this course. Combine concept search with filters for theory, worked examples, assessment and source course.

Current gap. The sidebar is the main discovery mechanism and does not offer faceted resource finding.

Access note. Assigned URL redirects to the official catalog; public catalog inspected, not the exercise player.

[Official source](https://openlearning.mit.edu/courses-programs/open-learning-library)

### 20. Stanford Engineering Everywhere

Reviewed surface — Public Convex Optimization I course.

Observed. Lecture Notes are listed as topic links paired with lecture numbers, above separate handout sections and an all-materials download.

Application to this course. Keep concise topic rows but add source lecture numbers and direct note/practice links.

Current gap. Current rows can connect concepts to original teaching material more explicitly.

Access note. Public course page inspected; no authentication required.

[Official source](https://see.stanford.edu/Course/EE364A)

### 21. OpenStax

Reviewed surface — Public textbook reader.

Observed. The reader combines a chapter table of contents with book search, highlights and print tools beside the current page.

Application to this course. Give each lesson a local outline and keep source and print actions near the reading surface.

Current gap. The global sidebar occupies more attention than the lesson's own structure.

Access note. Official page text and rendered browser screenshot reviewed.

[Official source](https://openstax.org/books/calculus-volume-1/pages/1-introduction)

### 22. Mathematics LibreTexts

Reviewed surface — Public library and reader controls.

Observed. The extracted interface exposes reader mode, text size, margin size, color options and page or full-book PDF downloads.

Application to this course. Offer reading controls within lesson mode rather than adding more global navigation.

Current gap. The app offers a theme switch but no local reading-width or text-size control.

Access note. Official extracted page reviewed. Direct browser capture returned a 403, so its visual composition was not verified.

[Official source](https://math.libretexts.org/)

### 23. Mathigon

Reviewed surface — Public tools and course homepage.

Observed. The navigation distinguishes Courses, Activities and Polypad, with the interactive tool prominent in the page body.

Application to this course. Keep lesson, practice and interactive lab modes visibly connected while giving each a clear job.

Current gap. The lab is a distant peer in the long global sidebar.

Access note. Official page and rendered browser homepage reviewed. No signed-in activity was tested.

[Official source](https://mathigon.org/)

### 24. Desmos

Reviewed surface — Public graphing calculator.

Observed. The calculator places an expression editor directly beside the graph canvas beneath a compact toolbar.

Application to this course. Pair mathematical input with the resulting visualization in one workspace.

Current gap. The current lab places input forms above graphs, requiring vertical travel between them.

Access note. Rendered public calculator reviewed in an isolated browser.

[Official source](https://www.desmos.com/calculator)

### 25. GeoGebra

Reviewed surface — Public calculator shell.

Observed. The visible calculator shell has a compact toolbar and on-screen mathematical keyboard at the bottom.

Application to this course. Make mathematical entry tools contextual to the active problem.

Current gap. The current answer area relies on plain text and standalone LaTeX notation.

Access note. Official extracted page and browser shell reviewed. The canvas was still loading, so graph interaction is outside this review.

[Official source](https://www.geogebra.org/calculator)

### 26. Paul’s Online Notes

Reviewed surface — Public differential-equations notes.

Observed. The navigation exposes subject and chapter hierarchies, while the reading page uses a compact text measure and related study resources.

Application to this course. Use a collapsible course outline and adjacent links for notes, examples and practice.

Current gap. The curriculum is a long flat scroll with limited local wayfinding.

Access note. Official page text and rendered browser view reviewed.

[Official source](https://tutorial.math.lamar.edu/Classes/DE/DE.aspx)

### 27. Math Insight

Reviewed surface — Public mathematics index.

Observed. The page separates highlighted explanations, recent pages and interactive applets, with topic threads and an index available in navigation.

Application to this course. Place a concept explanation and its relevant interactive demonstration in the same study journey.

Current gap. The current curriculum, lab and video pages require separate navigation.

Access note. Official extracted page and rendered browser view reviewed.

[Official source](https://mathinsight.org/)

### 28. BetterExplained

Reviewed surface — Public lesson and article homepage.

Observed. The page introduces an intuition-first approach and organizes lessons by mathematics subject with an accessible search field.

Application to this course. Begin with a short conceptual explanation before showing the formal derivation.

Current gap. The app's intuition sections exist but their presentation is visually similar to other text sections.

Access note. Official homepage and rendered view reviewed. Observations concern public content organization.

[Official source](https://betterexplained.com/)

### 29. 3Blue1Brown

Reviewed surface — Public video and lesson homepage.

Observed. The homepage gives the active video a large theater area and provides lesson search with subject filters below.

Application to this course. Give the active explanation or simulation more space and filter supporting videos by the current concept.

Current gap. Videos currently appear as lists detached from the lesson's main visual area.

Access note. Official extracted page and rendered homepage reviewed. No playback assessment was made.

[Official source](https://www.3blue1brown.com/)

### 30. Seeing Theory

Reviewed surface — Archived public interactive course.

Observed. The course presents six chapters, each divided into three named subtopics, and opens with a visual demonstration.

Application to this course. Use module-level paths and visual exploration to show how concepts connect.

Current gap. The current topic list shows categories but does not visualize prerequisite relationships.

Access note. Official archived site and rendered homepage reviewed. Archived status is explicit.

[Official source](https://seeing-theory.brown.edu/)

### 31. StatQuest

Reviewed surface — public video index.

Observed. The video index provides category jump links such as Statistics and Optimization Methods before its playlist list.

Application to this course. Add topic anchors for stability, estimation, optimal control, and constraints above the lesson list.

Current gap. The current eleven equally weighted navigation entries do not express a topic hierarchy.

Access note. Original /video-index/ redirected through a link to this readable official page; public text inspected, videos not played.

[Official source](https://statquest.org/video_index.html)

### 32. OpenIntro

Reviewed surface — public textbook resource page.

Observed. The textbook page groups resources with labels for all, videos, slides, labs, and other.

Application to this course. Give each control topic a small resource switcher for lesson, original excerpt, worked example, and practice.

Current gap. The existing global navigation makes resource types and topic destinations compete at the same level.

Access note. Official textbook page read without login; no teacher-only materials inspected.

[Official source](https://www.openintro.org/book/os/)

### 33. JavaScript.info

Reviewed surface — public tutorial catalog.

Observed. The tutorial catalog separates three numbered parts and nests lesson links under named subject groups.

Application to this course. Group the course into prerequisite foundations, controller design, and exam application, with indented topic links.

Current gap. The equal sidebar links flatten prerequisites and advanced material into one list.

Access note. Replacement for Stepik: both https://stepik.org/catalog and https://stepik.org/course/58852/promo returned no readable page content; JavaScript.info official public catalog inspected.

[Official source](https://javascript.info/)

### 34. Codecademy

Reviewed surface — public course catalog.

Observed. A 'Not sure where to begin?' quiz link appears near the top of the catalog before the topic menu.

Application to this course. Offer a short 'Find my starting point' diagnostic above the complete controls curriculum.

Current gap. The overview presents study choices but the flat navigation does not guide a student who cannot identify their weakest topic.

Access note. Public catalog inspected; quiz and authenticated lessons not completed.

[Official source](https://www.codecademy.com/catalog)

### 35. freeCodeCamp

Reviewed surface — public long-form learning article.

Observed. The full-book article has a numbered table of contents linking directly to its preface, chapters, and epilogue.

Application to this course. Put a compact linked outline at the start of long derivations so a student can jump to assumptions, derivation, example, and checks.

Current gap. Large serif headings establish sections, but the documented single reading column does not itself provide a local outline.

Access note. The requested /learn curriculum returned no readable content; this official full-book reading page was inspected instead. No claims about the interactive curriculum.

[Official source](https://www.freecodecamp.org/news/learn-to-code-book/)

### 36. Exercism

Reviewed surface — public track overview.

Observed. The Python track exposes distinct About Python, Learn, and Practice navigation links.

Application to this course. Separate conceptual learning from problem practice with a compact mode switch inside each topic.

Current gap. The current equal global links make topic selection and study mode selection visually similar.

Access note. Public track and concept overview inspected; automatic code analysis and mentoring were advertised but not tested.

[Official source](https://exercism.org/tracks/python)

### 37. The Odin Project

Reviewed surface — public learning path catalog.

Observed. Foundations is presented first, followed by the instruction to choose a learning path.

Application to this course. Present a prerequisite check before branching into estimation, optimization, or exam practice.

Current gap. The existing sidebar gives all destinations equal visual priority instead of indicating a recommended prerequisite stage.

Access note. Public All Paths page inspected without signing in.

[Official source](https://www.theodinproject.com/paths)

### 38. Full Stack Open

Reviewed surface — public lesson.

Observed. The React introduction begins with lettered section navigation linking Introduction to React, JavaScript, component state, and debugging.

Application to this course. Add compact in-topic tabs for intuition, derivation, example, and exercises above the reading column.

Current gap. The current course rail identifies destinations globally but does not give the active topic a clear local sequence.

Access note. Official public lesson inspected; course overview shell omitted content in extraction, so the concrete lesson URL was used.

[Official source](https://fullstackopen.com/en/part1/introduction_to_react/)

### 39. CS50

Reviewed surface — public weekly lesson/resource page.

Observed. Week 1 nests Notes, Slides, Source Code, Subtitles, Transcripts, and Video under its Lecture resource group.

Application to this course. Nest an original exam excerpt, transcription, explanation, and solution under each practice problem.

Current gap. Original midterm practice is a strength, but its supporting formats need a clearer local hierarchy than separate global destinations.

Access note. Official Week 1 public resource page inspected; downloads and external execution environment not opened.

[Official source](https://cs50.harvard.edu/x/weeks/1/)

### 40. LearnCpp

Reviewed surface — public summary and quiz lesson.

Observed. The chapter summary is followed by numbered quiz questions with a 'Show Solution' control for each answer.

Application to this course. End a concept recap with one retrieval question and reveal its worked solution beside that question.

Current gap. The current lesson rows and practice area could connect recap and immediate retrieval more tightly.

Access note. Official public quiz page read; solution controls were visible in the extracted page but were not interactively toggled.

[Official source](https://www.learncpp.com/cpp-tutorial/chapter-1-summary-and-quiz/)

### 41. W3Schools

Reviewed surface — public exercise catalog.

Observed. The Python exercise catalog shows a category filter input and a 0/108 completion counter above category exercise links.

Application to this course. Add a topic filter and a local completed/total counter immediately above the practice list.

Current gap. Local progress exists, but the current compact lesson rows do not combine filtering with progress at the point of choosing an exercise.

Access note. Replacement for Scrimba: homepage and https://scrimba.com/learn/htmlandcss returned no readable content; an attempted official articles page was inaccessible. W3Schools public exercise catalog inspected; account progress not tested.

[Official source](https://www.w3schools.com/python/python_exercises.asp)

### 42. DataCamp

Reviewed surface — public course outline.

Observed. The course outline groups named exercises under numbered chapters and gives each chapter a Start Chapter action.

Application to this course. Make each controls unit a small group of named tasks with its own start or resume action.

Current gap. An equal navigation list and lesson rows provide destinations but less sense of manageable sessions.

Access note. Official public course description and outline inspected; XP labels observed only as public outline text, not as evidence of tested reward behavior.

[Official source](https://www.datacamp.com/courses/intro-to-python-for-data-science)

### 43. Dataquest

Reviewed surface — public learning path outline.

Observed. The path page has local navigation links for Overview, Key skills, Path outline, Projects, Resources, and Certificate.

Application to this course. Use a local navigation strip inside an exam module for overview, skill targets, practice order, and source material.

Current gap. The persistent rail currently carries too many kinds of destinations without a second level for the active module.

Access note. Official public path page inspected; advertised in-browser feedback was not accessed or tested.

[Official source](https://www.dataquest.io/path/data-analyst/)

### 44. LeetCode

Reviewed surface — public problem catalog.

Observed. Topic links such as Array, Math, and Dynamic Programming include problem counts beside their names.

Application to this course. Show the number of available control problems beside each topic filter.

Current gap. The current navigation labels do not communicate practice coverage or how much material a selection contains.

Access note. Public problem catalog text inspected; no logged-in workspace or submission flow examined.

[Official source](https://leetcode.com/problemset/)

### 45. HackerRank

Reviewed surface — public problem catalog.

Observed. The algorithms catalog provides separate checkbox groups for Status, Skills, Difficulty, and Subdomains.

Application to this course. Let students filter controls practice by topic, confidence, completion, and difficulty in a compact filter area.

Current gap. The ten original exam problems are scanable, but rows alone do not support choosing a targeted revision set.

Access note. Public algorithms catalog inspected; checkbox outcomes and problem submissions not tested.

[Official source](https://www.hackerrank.com/domains/algorithms)

### 46. Project Euler

Reviewed surface — public problem archive.

Observed. The archive presents problems in a compact table with ID, Title, and Solved By columns.

Application to this course. Use a compact exam table with problem number, core skill, estimated time, and personal status.

Current gap. Existing compact rows are a good basis but could expose more comparable metadata without enlarging every problem into a card.

Access note. Official archive inspected; population solved counts should not be copied as a proposed student-performance feature.

[Official source](https://projecteuler.net/archives)

### 47. Saylor Academy / Saylor University

Reviewed surface — public course catalog homepage.

Observed. The catalog homepage places course counts beside its Browse by Subject links.

Application to this course. Put compact coverage counts beside the course's major topic groups.

Current gap. Eleven equal sidebar links do not reveal the relative amount of material available in each area.

Access note. Public catalog homepage inspected. An attempted course at https://learn.saylor.org/course/view.php?id=6 explicitly reported unavailable to students, so no lesson-interface inference is made. Site currently identifies itself as Saylor University.

[Official source](https://learn.saylor.org/)

### 48. OpenLearn

Reviewed surface — public course catalog.

Observed. The catalog includes Resource length filters for 1–3, 4–9, 10–24, and 24+ hours.

Application to this course. Offer 10-minute recap, 25-minute practice, and full exam session choices based on honest task estimates.

Current gap. The current navigation organizes destinations but does not help a learner choose work that fits available study time.

Access note. Official public catalog inspected; filter controls observed but not submitted.

[Official source](https://www.open.edu/openlearn/free-courses/full-catalogue)

### 49. FutureLearn

Reviewed surface — public subject catalog.

Observed. Course result links display duration in weeks and expected hours per week beside the course title.

Application to this course. Put estimated effort beside each controls lesson or practice session before the learner opens it.

Current gap. The current lesson rows emphasize titles and progress more than the time commitment needed to act.

Access note. Official public subject catalog inspected; enrolled course interface and subscription features not accessed.

[Official source](https://www.futurelearn.com/subjects/science-engineering-and-maths-courses)

### 50. Alison

Reviewed surface — public subject catalog page.

Observed. The engineering page offers three goal links for improving knowledge, exploring a career path, and exploring hobbies and interests.

Application to this course. Replace broad commercial goals with a course-specific entry choice: understand concepts, repair weak spots, or rehearse the exam.

Current gap. The existing equal navigation gives every tool the same weight instead of routing a student by immediate study intent.

Access note. Official engineering catalog page inspected; only public goal links are claimed, with no inference about personalized recommendations.

[Official source](https://alison.com/courses/engineering)
