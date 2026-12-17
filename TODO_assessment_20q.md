# Assessment 20Q Implementation Plan (SkillLens)

- [ ] Step 1: Inspect existing assessment wiring (assessment.html, assessment_result.html, static/assessment.js, questions.json)
- [ ] Step 2: Create/replace `data/data/questions.json` with 20 questions grouped by difficulty buckets (Easy/Intermediate/Intermediate+Advanced/Advanced) and with target skills per question.
- [ ] Step 3: Implement assessment engine in `static/assessment.js` (render questions, handle Next/Prev, store answers, enforce timer auto-submit).
- [ ] Step 4: Implement behavior tracking in `static/assessment.js`:
  - [ ] pasteAttempts (count paste events)
  - [ ] tabSwitches (document.visibilitychange)
  - [ ] avgResponseTime (mean response delta per question)
  - [ ] human authenticity / AI probability heuristic (compute `humanScore` + `aiProbability`).
- [ ] Step 5: Exit handling in `static/assessment.js`:
  - [ ] show warning and prevent leaving; do not allow exit (force completion).
- [ ] Step 6: Backend integration in `app.py`:
  - [ ] Add POST route `/assessment-submit` to compute score + strengths/missing skills + roles + radar + roadmap.
- [ ] Step 7: Frontend submit flow:
  - [ ] On submit, call `/assessment-submit`, store response JSON into sessionStorage `assessmentReport`.
  - [ ] Redirect to `/assessment-result`.
- [ ] Step 8: Ensure `templates/assessment_result.html` works without layout/theme changes.
- [ ] Step 9: Manual test checklist:
  - [ ] 20 questions appear in correct difficulty order.
  - [ ] Timer ends => auto-submit.
  - [ ] Paste/tab switching counters update.
  - [ ] report renders radar chart + strengths/missing + roles.

