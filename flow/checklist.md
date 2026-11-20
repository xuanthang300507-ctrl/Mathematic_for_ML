# A4 — Definition of Done (DoD)
## Mathematics for Machine Learning with Python

**Version:** 1.0  
**Related documents:** `flow.mmd`, `RULES.md`, `prompt_templates.md`  
**Scope:** A7 Pilot and Chapters 1–6

---

## 1. Purpose

This checklist defines measurable acceptance criteria for mathematical functions and programming exercises developed using the controlled Vibe Coding workflow.

A task is considered complete only when its mathematical correctness, implementation quality, independent verification, and student understanding have been demonstrated.

## 2. Definition of Done — Mathematical Function

### Gate 1 — Specification and Oracle

- [ ] F01. The relevant chapter `spec.md` documents the function's mathematical objective.
- [ ] F02. The relevant mathematical formula is provided.
- [ ] F03. Input types, dimensions, and constraints are defined.
- [ ] F04. Output type and expected shape are specified.
- [ ] F05. Assumptions and relevant edge cases are documented.
- [ ] F06. At least one independent oracle is established before implementation.

**Acceptance:** All F01–F06 must be satisfied before code generation.

### Gate 2 — Implementation and Understanding

- [ ] F07. The algorithm is implemented according to the mathematical specification.
- [ ] F08. Restricted library functions are not used to replace required manual algorithms.
- [ ] F09. The implementation follows `RULES.md` and does not mutate input arrays in place unless the specification permits it.
- [ ] F10. The function includes appropriate type hints.
- [ ] F11. A docstring explains the mathematical formula, parameters, return values, and assumptions.
- [ ] F12. Invalid inputs are handled explicitly where appropriate.
- [ ] F13. Numerical limitations and computational complexity are explained.
- [ ] F14. A student can explain the algorithm and connect the code to its mathematical formula.

**Acceptance:** All applicable criteria F07–F14 must be satisfied before verification.

### Gate 3 — Independent Verification

- [ ] F15. At least one known analytical test case passes.
- [ ] F16. Typical valid inputs are tested.
- [ ] F17. Relevant boundary conditions are tested.
- [ ] F18. Invalid input behavior is tested.
- [ ] F19. Results are compared with an independent oracle.
- [ ] F20. Numerical differences satisfy justified tolerances.
- [ ] F21. All required automated tests pass.
- [ ] F22. The tests do not rely on the function under test to generate their expected results.

**Acceptance:** All applicable criteria F15–F22 must pass.

### Finalization

- [ ] F23. Code is readable and follows the agreed naming conventions.
- [ ] F24. Related documentation has been updated.
- [ ] F25. Relevant changes are committed to Git.
- [ ] F26. Actual AI interactions and verification evidence are preserved.
- [ ] F27. Regression tests pass after any refactoring.

**Function DoD:** All mandatory and applicable criteria are satisfied.

Any non-applicable criterion must have a documented justification. A required mathematical or verification criterion cannot be marked non-applicable merely to bypass a failing check.

---

## 3. Definition of Done — Mathematical Exercise

In addition to the function checklist:

### Problem Definition

- [ ] E01. The exercise statement is clearly written.
- [ ] E02. Input data and expected outputs are concrete.
- [ ] E03. Mathematical notation and assumptions are consistent.
- [ ] E04. The exercise belongs to the assigned chapter and covers its required mathematical content.

### Mathematical Reasoning

- [ ] E05. Relevant formulas are explained or derived.
- [ ] E06. The solution method is mathematically justified.
- [ ] E07. The computed results are interpreted in the context of the problem.

### Verification

- [ ] E08. The result is independently verified.
- [ ] E09. Numerical error is evaluated where relevant.
- [ ] E10. Relevant edge cases are considered.
- [ ] E11. Required tests pass.

### Documentation and Reflection

- [ ] E12. The exercise specification is documented.
- [ ] E13. Source code and tests are included.
- [ ] E14. Verification results are recorded.
- [ ] E15. The student can explain and defend the solution.
- [ ] E16. Relevant AI interactions and corrections are preserved.
- [ ] E17. Mathematical limitations and lessons learned are documented.

**Exercise DoD:** The exercise is complete only when all mandatory and applicable function and exercise criteria pass.

---

## 4. Chapter-Level Completion Checklist

For each chapter:

- [ ] Required algorithms have been implemented.
- [ ] Relevant sample exercises from the lecture have been addressed according to the assignment.
- [ ] At least one original basic exercise is completed.
- [ ] At least one original Machine Learning application exercise is completed.
- [ ] Original exercises have concrete data and independently verifiable answers.
- [ ] `spec.md` is complete.
- [ ] Source code is included in `src/`.
- [ ] Automated tests are included in `tests/`.
- [ ] Representative prompts are preserved in `prompts.md`.
- [ ] At least two representative prompts are documented, including one actual incorrect or insufficient AI response.
- [ ] `analysis.md` contains approximately one page of mathematical analysis and reflection.
- [ ] Relevant critical questions from the assignment are addressed.
- [ ] Chapter tests pass.
- [ ] Group members understand the submitted implementations.

**Additional Chapter 4 requirements:**

- [ ] `selfstudy.md` contains 1–2 pages written in students' own words.
- [ ] Three to five self-created questions and answers are included.

---

## 5. Verification Evidence

For each implemented function or exercise, record:

| Field | Required information |
|---|---|
| Task ID | Chapter and function/exercise identifier |
| Specification | Relevant `spec.md` section |
| Oracle | Analytical result, property, or library |
| Test command | Exact command used |
| Test result | Actual observed pass/fail result |
| Numerical error | Measured error where applicable |
| Edge cases | Tested boundary conditions |
| Student review | Reviewer and explanation status |
| Final status | PASS / FAIL / NOT TESTED |

Do not mark a test as PASS without observing its result.

Example test command:

```bash
python -m pytest tests/ -v
```

The command must be executed in the configured project environment.

---

## 6. Acceptance Decision

A task may have one of three statuses:

**PASS**

All mandatory criteria are satisfied, verification evidence is available, and the student can explain the algorithm.

**FAIL**

One or more mandatory criteria are not satisfied, including failing tests, incorrect mathematics, or unresolved verification problems.

**NOT TESTED**

The task has not yet undergone the required verification.

A task with NOT TESTED status must not be marked complete.

---

## 7. Reviewer Sign-Off Template

**Task ID:** [task_id]  
**Function / Exercise:** [name]  
**Chapter:** [chapter]  
**Reviewer:** [student_name]  
**Review Date:** [YYYY-MM-DD]

**Gate 1:** PASS / FAIL  
**Gate 2:** PASS / FAIL  
**Gate 3:** PASS / FAIL  
**Documentation:** PASS / FAIL

**Final Decision:** PASS / FAIL / NOT TESTED

**Evidence:** [test report, commit reference, or file path]

**Comments:** [remaining issues or justification]

---

## 8. Final Principle

**A mathematical implementation is complete only when it is specified, understood, independently verified, tested, and documented.**

Successful code execution alone is not proof of correctness.

---

**End of A4 — Definition of Done v1.0**