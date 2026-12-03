# Guided Study Implementation Plan

> Execute inline with superpowers:executing-plans. The user approved prototype 1 and selected XP, quests and achievements.

**Goal:** Implement Guided study in the main app with meaningful persistent study rewards.

**Architecture:** Keep the existing app and SQLite state. A separate rewards module derives XP, quests and badges from authoritative records. Integrate it through `/api/state`, add first-review events to lesson saves, and use an additional stylesheet for the selected visual system.

**Tech stack:** Python standard library/SQLite, vanilla JavaScript, CSS, local fonts, Playwright verification.

**Spec:** `docs/superpowers/specs/2026-11-18-guided-study-design.md`

## Constraints and review focus

Preserve every course route and existing mastery rules. No dependencies or writes to real study records during tests. Do not award repeat-save XP. Account for date boundaries, future records, legacy completed lessons, backup restores, long mathematical content, mobile navigation and printing.

## Tasks

- [x] Add failing reward tests for caps, incomplete work, historical progress, streaks, quests and backups. Implement `rewards.study_rewards` and first-review event handling. Expose rewards and recommendations in state.
- [x] Apply the approved typography, colors, grouped navigation, Today layout and expandable curriculum. Integrate level progress, quests, badges and accessible award feedback.
- [x] Run the existing Python suite and browser regression. Inspect desktop/mobile/light/dark together, fix defects and confirm. Record final results.

## Verification and decisions

36 Python tests passed. Browser checks passed all destinations and six widths (320, 390, 740, 741, 1024 and 1440), both themes, lesson saving, duplicate saves, generated practice, full quest completion, achievements and reload persistence. Mutations used a temporary database. The extension-element layout regression passed six widths. The printed PDF has exactly four pages and excludes navigation/header. JavaScript syntax checks passed. Impeccable detector returned no findings for guided CSS/JS.

Independent review identified premature legacy credit for future-dated lessons. Added a failing regression, then corrected the fallback. Browser testing reproduced a lesson status write after navigation; feedback now targets the submitting form even when detached. Daily lesson activity is separate from first-review rewards so quests remain usable after all lessons have been reviewed. Undated older lessons retain lifetime credit without invented study dates.
