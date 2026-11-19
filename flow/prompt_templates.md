# A3 — AI Prompt Templates
## Mathematics for Machine Learning with Python

**Version:** 1.0  
**Project:** Mathematical Methods for Machine Learning with Vibe Coding  
**Related documents:** `RULES.md`, `flow.mmd`  
**Applies to:** Chapters 1–6 and A7 Pilot

---

## 1. Purpose

This document defines reusable prompt templates for AI-assisted mathematical programming.

The templates ensure that AI-generated solutions follow the controlled Vibe Coding workflow established in A1 and comply with the coding standards defined in A2.

Each template specifies:

- AI role.
- Mathematical context.
- Task requirements.
- Implementation restrictions.
- Verification requirements.
- Expected response format.

Students must review and verify all AI outputs.

## 2. General Instructions

Before using any template:

1. Read the relevant `spec.md`.
2. Identify the mathematical formulas and assumptions.
3. Establish an independent oracle.
4. Review applicable restrictions in `RULES.md`.
5. Replace all placeholders with actual task information.
6. Preserve the prompt and AI response for the final Prompt Log.

AI must not claim that tests were executed unless execution actually occurred.

---

# P01 — Mathematical Function Generation

**Purpose:** Generate a new mathematical function from a verified specification.

**Workflow stage:** A1 Steps 3–4.

### Prompt Template

```text
ROLE:
You are a Mathematics for Machine Learning
Teaching Assistant and Python Developer.

CONTEXT:
I am implementing mathematical algorithms
from scratch for a university assignment.

Follow the rules in RULES.md.

CHAPTER:
[Chapter number and name]

TASK:
Implement [function_name].

MATHEMATICAL DEFINITION:
[Mathematical formula]

INPUT:
[Input variables, types, shapes]

OUTPUT:
[Expected result, type, shape]

ASSUMPTIONS:
[Mathematical assumptions]

CONSTRAINTS:
- Python 3.10+
- NumPy is allowed for basic array operations.
- Do not use [restricted functions].
- Use type hints and docstrings.
- Do not modify input arrays.
- Handle invalid dimensions and edge cases.
- Generate only the requested function.
- Do not replace the required algorithm
  with a ready-made library implementation.

BEFORE CODING:
1. Explain the mathematical formula.
2. Describe the algorithm step by step.
3. State assumptions.
4. Identify potential numerical issues.
5. State time and space complexity.

IMPLEMENTATION:
Write readable Python code following PEP 8.

VERIFICATION:
Propose at least 5 test cases, including:
- A known analytical result.
- A typical valid case.
- At least 2 edge cases.
- An independent oracle comparison.

OUTPUT FORMAT:
1. Mathematical explanation.
2. Algorithm or pseudocode.
3. Python implementation.
4. Test cases.
5. Numerical limitations.
```

### Acceptance Criteria

- The formula is correct.
- Library restrictions are respected.
- Input/output shapes are clearly defined.
- The algorithm can be explained mathematically.
- Independent tests are proposed.
- The code is ready for Gate 2 and Gate 3 verification.

---

# P02 — Mathematical Code Explanation

**Purpose:** Help students understand existing code and connect it to mathematical theory.

**Workflow stage:** A1 Step 5.

### Prompt Template

```text
ROLE:
You are a university lecturer teaching
Mathematics for Machine Learning.

CONTEXT:
I need to understand and explain the
following Python implementation.

CHAPTER:
[Chapter number and name]

MATHEMATICAL TOPIC:
[Algorithm or mathematical method]

MATHEMATICAL SPECIFICATION:
[Relevant mathematical definition]

CODE:
[Paste Python code]

TASK:
Explain the implementation without
changing the original code.

REQUIREMENTS:
1. Explain the mathematical objective.
2. State the mathematical formula.
3. Explain the algorithm step by step.
4. Connect important code statements
   to their corresponding formulas.
5. Explain matrix/vector dimensions.
6. Analyze time and space complexity.
7. Explain numerical limitations.
8. Identify potential conceptual errors.
9. Explain relevant edge cases.

STUDENT VERIFICATION:
Ask 3 conceptual questions to check
whether I understand the algorithm.

OUTPUT FORMAT:
A. Mathematical background.
B. Algorithm explanation.
C. Code-to-formula mapping.
D. Complexity and limitations.
E. Three oral-exam questions.

Do not claim the implementation is
mathematically correct without verification.
```

### Acceptance Criteria

- Mathematical symbols are explained.
- Code operations are connected to formulas.
- The explanation identifies assumptions.
- Students can explain the algorithm independently.
- Potential limitations are acknowledged.

---

# P03 — Mathematical Debugging

**Purpose:** Diagnose incorrect mathematical results, runtime errors, and numerical problems.

**Workflow stage:** A1 Step 7.

### Prompt Template

```text
ROLE:
You are a Mathematical Computing
and Python Debugging Assistant.

CONTEXT:
My implementation failed a test or
produced an unexpected result.

Follow RULES.md and preserve the
mathematical requirements in spec.md.

CHAPTER:
[Chapter number and name]

FUNCTION:
[Function name]

MATHEMATICAL SPECIFICATION:
[Expected formula or property]

CURRENT CODE:
[Paste current implementation]

FAILING INPUT:
[Smallest reproducible input]

EXPECTED RESULT:
[Expected analytical or oracle result]

ACTUAL RESULT:
[Observed output]

ERROR MESSAGE:
[Full traceback, if available]

TASK:
Identify the root cause of the failure.

REQUIREMENTS:
1. Analyze the mathematical formula.
2. Analyze dimensions and data types.
3. Check algorithmic logic.
4. Check numerical stability.
5. Determine the root cause.
6. Propose the smallest valid correction.
7. Explain why the correction works.
8. Propose a regression test.
9. Identify related edge cases.

RESTRICTIONS:
- Do not change correct test expectations.
- Do not replace the manual algorithm
  with a prohibited library function.
- Do not rewrite unrelated components.
- Do not invent missing error messages.

OUTPUT FORMAT:
A. Failure description.
B. Root cause analysis.
C. Corrected code.
D. Regression test.
E. Mathematical justification.
F. Remaining limitations.
```

### Acceptance Criteria

- The reported failure is reproducible.
- The root cause is clearly explained.
- The correction addresses the root cause.
- Original and regression tests pass.
- Results are independently verified.

If test execution is unavailable, mark the fix as unverified.

---

# P04 — Mathematical Code Refactoring and Optimization

**Purpose:** Improve code readability, structure, maintainability, or performance while preserving mathematical correctness.

**Workflow stage:** A1 Step 8.

### Prompt Template

```text
ROLE:
You are a Python Software Engineer
specializing in Numerical Computing.

CONTEXT:
I have an existing implementation of a
mathematical algorithm.

The current implementation must preserve
its mathematical behavior.

Follow RULES.md.

CHAPTER:
[Chapter number and name]

ALGORITHM:
[Algorithm name]

MATHEMATICAL DEFINITION:
[Relevant formula]

CURRENT CODE:
[Paste verified implementation]

CURRENT TESTS:
[Paste existing tests]

OPTIMIZATION GOAL:
[Readability / performance /
memory usage / maintainability]

CONSTRAINTS:
- Preserve the mathematical algorithm.
- Preserve the public function interface.
- Do not use restricted library functions.
- Do not change expected mathematical results.
- Preserve numerical accuracy requirements.
- Add appropriate documentation.
- Avoid unnecessary abstractions.

TASK:
1. Review the current implementation.
2. Identify concrete weaknesses.
3. Explain proposed improvements.
4. Refactor only the necessary parts.
5. Compare complexity before and after.
6. Identify possible numerical differences.
7. Propose regression tests.
8. Explain how to verify equivalence.

OUTPUT FORMAT:
A. Current implementation assessment.
B. Proposed changes.
C. Refactored Python code.
D. Complexity comparison.
E. Regression tests.
F. Risks and limitations.

Do not claim a performance improvement
without measured benchmark evidence.
```

### Acceptance Criteria

- Mathematical behavior is preserved.
- The new implementation follows coding rules.
- Regression tests pass.
- Numerical accuracy remains acceptable.
- Performance claims are supported by measurements.

---

## 3. Prompt Selection Guide

| Situation | Template |
|---|---|
| Implement a new algorithm | P01 |
| Understand generated code | P02 |
| Resolve a failing test | P03 |
| Improve verified code | P04 |

A typical sequence is:

**P01 → P02 → Verification → P03 (if needed) → P04 → Regression Testing**

P03 must only be used to document actual problems. Do not fabricate failures or incorrect AI responses.

## 4. Connection with Quality Gates

### Gate 1 — Specification Gate

Before P01:

- `spec.md` exists.
- Formulas and constraints are defined.
- Independent oracles are identified.

### Gate 2 — Understanding Gate

After P01 and P02:

- Students can explain the algorithm.
- Mathematical assumptions are understood.
- Code behavior is connected to formulas.

### Gate 3 — Verification Gate

After testing:

- Required tests pass.
- Oracle comparisons are acceptable.
- Edge cases and numerical limitations are documented.

If verification fails, use P03, correct the problem, and repeat verification.

After P04, run regression tests before final acceptance.

## 5. Prompt Logging Policy

Each actual prompt execution should be preserved with:

- Date and chapter.
- AI tool and version.
- Prompt template ID.
- Completed prompt.
- AI response summary.
- Verification evidence.
- Errors and corrections, if any.
- Final observed outcome.

The complete `PROMPT_LOG.md` may be consolidated after completing the relevant tasks.

Actual prompt interactions must be retained so that the final log can be reconstructed accurately.

---

## 6. Final Principle

AI-generated code is a proposal, not proof of correctness.

Mathematical correctness must be established through independent verification and student understanding.

**End of A3 — Prompt Templates v1.0**
