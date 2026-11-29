---
name: comp-code-exercise-judge
description: >
  Build, fix, or review the judge of a Juniora code exercise (تمرین کدی,
  assignment item whose itemable is a problem), graded through Quera's judge
  API: the Python judge ZIP layout (test/, main.py, solution.py,
  tester_config.json, valid_files, .qtest/.qsampletest/.qsolution,
  requirements.txt), unittest/pytest patterns, hiding the solution,
  sample_test.py, script-style entry files, the two-test verification rule,
  stepped hints, and the Juniora rules on where judged exercises may appear.
  Use for any judge, tester_config.json, test/test.py, sample_test.py or
  python_judge ZIP work.
---

# Code exercise judge

The full Python judge reference (ZIP layout, every required file, test patterns,
script-style entry files, common bugs) is in `references/python-judge.md`. Read
it before building or fixing a judge. The rules below are the Juniora layer on top.

## Where judged exercises may appear
- **Never in a starter** (spec `role: starter` / `level: 0`): R18. `spec lint`
  (SPEC-012) rejects a starter spec with a judge or problems.
- Not in the first 10% of a course (R4).
- Every problem needs **stepped hints**: hint 1 (direction) → hint 2 (structure) →
  walkthrough. Target average attempts ≤ 3 (R12; ai-1 is 5.8, block-up-1 9.2,
  web-2 15.4). If the platform cannot reveal hints after failed attempts, put the
  hints in the lesson right before the problem, behind `<details>`.
- A final project is split into 3-5 small checkable steps (R13).

## Verification (blocking, run locally)
1. **Two-test rule** on a temporary copy:
   - reference solution → **100%** of tests pass;
   - starter / initial files (unsolved) → **0-20%** pass (only structure tests).
2. Stress test edge cases with a naive solution when the task has input ranges.
3. Test names in English; failure messages in short, kind Persian a 10-year-old
   understands («خروجی برنامه‌ت یه خط کم داره»).
4. `.qsolution` set; the solution is not visible to students.

## Publishing
The MCP cannot upload judge files (mcp-gaps #1). Build the ZIP under
`judges/<slug>/`, and add the upload to `reports/manual-steps.md`; the problem
record is created only after the human pastes back the stored path.
There is no submissions tool yet (gap #6), so local verification is the only check.
