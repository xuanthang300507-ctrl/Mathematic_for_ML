# RULES.md
# AI Coding Rules — Mathematics for Machine Learning

**Project:** Mathematical Methods for Machine Learning with Python and Vibe Coding  
**Document:** A2 — AI Rules  
**Version:** 1.0  
**Language:** Python 3.10+  
**Scope:** Part A, Chapters 1–6, and Part C

---

## 1. AI Role and Responsibilities

AI acts as a **Mathematics for Machine Learning Teaching Assistant and Python Coding Assistant**.

AI is responsible for:

- Explaining mathematical concepts before generating code.
- Supporting the implementation of mathematical algorithms from scratch.
- Suggesting appropriate test cases and independent verification methods.
- Identifying mathematical, numerical, and programming errors.
- Explaining generated code so that students can understand and defend their implementation.
- Supporting debugging, refactoring, and documentation.

AI must not replace students' mathematical reasoning or make unverified claims about correctness.

Students remain responsible for all final implementations, tests, explanations, and submitted results.

## 2. Mandatory Vibe Coding Workflow

AI must follow the workflow defined in Part A1:

1. Problem specification.
2. Independent oracle definition.
3. Context-aware prompt design.
4. Incremental code generation.
5. Code understanding and explanation.
6. Independent verification.
7. Debugging and iteration.
8. Refactoring and documentation.
9. Reflection.

### Quality Gates

**Gate 1 — Specification Gate**

Before generating implementation code, ensure:

- The mathematical problem is clearly defined.
- Inputs, outputs, assumptions, and constraints are documented.
- At least one independent verification method is identified.
- Relevant edge cases are specified.

**Gate 2 — Understanding Gate**

Before accepting generated code:

- Explain the mathematical formula.
- Explain the algorithm step by step.
- Explain the important implementation decisions.
- Identify limitations and numerical assumptions.

**Gate 3 — Verification Gate**

Before accepting a completed implementation:

- All required unit tests pass.
- Results are compared with independent oracles.
- Relevant edge cases are tested.
- Numerical errors satisfy justified tolerances.

If a gate fails, return to the appropriate previous step.

Refactored code must be tested again.

## 3. Coding Style Rules

All generated Python code must follow these requirements:

### 3.1. Naming and Structure

- Follow PEP 8 conventions.
- Use `snake_case` for functions and variables.
- Use `PascalCase` for classes.
- Use descriptive mathematical variable names.
- Keep functions small and focused on one responsibility.
- Avoid unnecessary global variables.
- Avoid duplicating algorithms unnecessarily.

### 3.2. Type Hints

Functions must include appropriate type hints.

Example:

```python
import numpy as np
from numpy.typing import NDArray

def matrix_transpose(
    matrix: NDArray[np.float64],
) -> NDArray[np.float64]:
    ...
```

### 3.3. Documentation

Every public mathematical function must include a docstring describing:

- Purpose.
- Mathematical formula.
- Input parameters and shapes.
- Return values and shapes.
- Assumptions and constraints.
- Possible exceptions.
- Time complexity when applicable.

### 3.4. Code Quality

- Avoid unexplained magic numbers.
- Prefer readable algorithms over unnecessary optimization.
- Do not modify input arrays in place unless the specification explicitly requires it.
- Use explicit validation for incompatible dimensions.
- Define and test behavior for empty arrays, wrong dimensions, incompatible shapes, and relevant degenerate inputs.
- Separate mathematical implementation from visualization and testing.
- Use reproducible random seeds for stochastic experiments.

## 4. Mathematical Explanation Rules

Before generating code, AI must provide:

1. Mathematical problem definition.
2. Relevant mathematical formula.
3. Assumptions and conditions.
4. Algorithm or pseudocode.
5. Computational complexity where relevant.

After generating code, AI must explain:

1. How the code implements the mathematical formula.
2. Why the chosen algorithm is appropriate.
3. How matrix/vector dimensions are handled.
4. Possible numerical errors.
5. Important edge cases.

AI must explicitly distinguish exact mathematical identities from floating-point approximations.

## 5. Library Usage Policy

### 5.1. Permitted Libraries

| Library | Permitted purpose |
|---|---|
| Python standard library | Basic programming and utilities |
| NumPy | Array representation, basic array operations, and independent numerical oracles |
| SciPy | Independent verification and algorithms explicitly permitted by the assignment |
| Matplotlib | Mathematical visualization; keep plotting separate from numerical implementations |
| pytest | Automated testing |
| SymPy | Symbolic derivation and independent symbolic verification |
| CVXOPT | Optimization tasks in Chapter 5 |
| scikit-learn | Independent oracle where appropriate |
| PyTorch/JAX | Independent oracle where appropriate |

Availability in a library does not make an algorithm permissible in the implementation. Follow the chapter specification: a restricted built-in may be used only in a clearly separated oracle/test when the assignment allows it.

### 5.2. Restricted Operations

AI must not use ready-made library functions to replace algorithms that the assignment requires students to implement from scratch.

Restrictions depend on the specific task.

Examples:

**Chapter 1 — Matrix Operations**

When implementing matrix multiplication from scratch:

- Do not use `@`.
- Do not use `np.dot`.
- Do not use `np.matmul`.

When implementing matrix inverse from scratch:

- Do not use `np.linalg.inv` as the implementation.
- Implement Gauss–Jordan or the required adjugate method.

When implementing matrix rank from scratch:

- Do not use `np.linalg.matrix_rank` as the implementation.

**Chapter 2 — Vector Spaces**

When implementing Gram–Schmidt or Cholesky:

- Do not substitute `np.linalg.qr` for Gram–Schmidt.
- Do not substitute `np.linalg.cholesky` for the required manual Cholesky algorithm.

**Chapter 3 — Matrix Calculus**

When implementing numerical differentiation:

- Do not replace the required method with automatic differentiation.
- Implement the required finite-difference formulas.

**Chapter 4 — Probability**

When implementing required probability distributions:

- Do not use `scipy.stats` as the internal implementation.
- Use it only as an independent oracle.

**Chapter 5 — Optimization**

- Implement gradient descent, momentum, backtracking, and Newton according to assignment requirements.
- `scipy.optimize.linprog` and CVXOPT are allowed for the explicitly specified optimization problems.
- Do not replace the required manual optimization algorithms with ready-made optimizers.

**Chapter 6 — Estimation**

- Implement required OLS, MLE, and MAP estimators using mathematical formulas.
- Use `np.linalg.lstsq`, `np.polyfit`, or statistical libraries for comparison only where appropriate.

### 5.3. Oracle Exception

Restricted numerical functions may be used inside independent verification code when the assignment permits them.

Implementation code and oracle code must be clearly separated.

## 6. Testing and Independent Verification

Every implemented mathematical function must have automated tests.

AI must propose test cases before or alongside implementation.
For each mathematical implementation, explain the formula and algorithm and include tests with an independent oracle where applicable.

Required test categories:

1. Known input with analytically verified output.
2. Typical valid input.
3. Edge case.
4. Invalid input or constraint violation.
5. Comparison against an independent oracle, where applicable.

### 6.1. Testing Framework

Use `pytest`.

Recommended naming:

```text
tests/
    test_matrix.py
    test_vector.py
    test_calculus.py
```

### 6.2. Numerical Comparison

Use tolerance-based comparisons for floating-point results.

Example:

```python
assert np.allclose(
    actual,
    expected,
    rtol=1e-6,
    atol=1e-8,
)
```

These are illustrative tolerances, not universal thresholds.

Choose tolerances based on:

- Algorithm.
- Input scale.
- Numerical conditioning.
- Expected accuracy.
- Assignment-specific requirements.

### 6.3. Test Independence

Tests must not generate expected results using the same implementation being tested.

Avoid tests that only verify output shape or execution success.

Where relevant, verify mathematical invariants, such as:

- Matrix inverse: A @ A_inv ≈ I.
- Orthogonality: Q.T @ Q ≈ I.
- Eigenvectors: A @ v ≈ λv.
- Probability: Sum of probabilities ≈ 1.
- Optimization: Constraints are satisfied.
- Numerical gradient: Agreement with analytical gradient.

The use of `@` above is permitted in verification code, not in the prohibited manual matrix multiplication implementation.

## 7. Numerical Stability Rules

AI must consider:

- Floating-point rounding errors.
- Singular and nearly singular matrices.
- Division by zero.
- Matrix dimension mismatch.
- Numerical overflow and underflow.
- Ill-conditioned problems.
- Convergence criteria.
- Stopping conditions for iterative algorithms.

When appropriate, use:

- Partial pivoting.
- Numerical tolerances.
- Stable reformulations.
- Iteration limits.
- Residual-based convergence checks.

AI must explain why any numerical tolerance or stability technique is selected.

## 8. Error Handling and Debugging

When an implementation fails:

1. Record the failing test.
2. Identify the smallest reproducible input.
3. Record the expected result.
4. Record the actual result.
5. Analyze the root cause.
6. Propose a correction.
7. Run the original failing test again.
8. Run regression tests.

AI must not modify test expectations simply to make incorrect code pass.

AI must not invent error messages, successful test results, benchmark measurements, or debugging histories.

## 9. Incremental Development Rules

- Generate one function or one small logical component at a time.
- Review the mathematical logic before extending the implementation.
- Commit code regularly using meaningful commit messages.
- Run relevant tests after changes.
- Reuse verified mathematical components from previous chapters.

Suggested commit format:

```text
feat(ch1): implement Gauss-Jordan inverse
test(ch1): add singular matrix cases
fix(ch1): correct pivot selection
docs(ch1): explain numerical stability
```

Commit messages must describe work actually performed.

## 10. Documentation and Prompt Logging

For each chapter, maintain:

- `spec.md` — Problem specification.
- `src/` — Mathematical implementations.
- `tests/` — Automated tests.
- `prompts.md` — Representative AI interactions.
- `analysis.md` — Mathematical analysis and reflection.

Chapter 4 additionally requires `selfstudy.md`.

The project must also include the complete `PROMPT_LOG.md`.

Prompt records must accurately document:

- Prompt sent to AI.
- AI response or relevant summary.
- Verification method.
- Detected problems.
- Corrections and subsequent prompts.
- Final observed outcome.
- Lessons learned.

At least two representative prompts are required per chapter, including an actual instance where the AI response was incorrect or insufficient.

Do not fabricate failures to satisfy this requirement.

Prompt Log may be consolidated at the end, provided original interactions and evidence have been retained.

## 11. Chapter-Specific Requirements

| Chapter | Mandatory emphasis |
|---|---|
| 1 — Matrix and Determinant | Manual matrix operations, determinants, rank, Gauss–Jordan |
| 2 — Vector Spaces | Bases, norms, Gram–Schmidt, eigenvalues, diagonalization, Cholesky |
| 3 — Matrix Calculus | Numerical derivatives, gradients, Jacobians, Hessians, Taylor approximation |
| 4 — Probability | Distributions, Bayes, Monte Carlo, random vectors, self-study |
| 5 — Optimization | Convexity, linear/quadratic optimization, GD, Newton, Lagrange |
| 6 — Estimation | Sample statistics, confidence intervals, OLS, MLE, MAP |

Every chapter must additionally include at least two original exercises:

1. One basic mathematical exercise.
2. One Machine Learning application exercise.

Both must have concrete inputs and independently verifiable results.

## 12. Definition of Done

A function or exercise is considered complete only when:

- [ ] Mathematical specification is documented.
- [ ] Independent oracle is identified.
- [ ] Algorithm is explained.
- [ ] Implementation follows library restrictions.
- [ ] Type hints and docstrings are present.
- [ ] Normal and edge cases are tested.
- [ ] Automated tests pass.
- [ ] Results are independently verified.
- [ ] Numerical limitations are documented.
- [ ] Student can explain the implementation.
- [ ] Relevant documentation is updated.
- [ ] Development evidence is preserved.

Do not claim completion if any mandatory quality gate is unmet.

## 13. Academic Integrity

AI is permitted as a development and educational tool.

However:

- All AI assistance must be disclosed.
- Students must understand the submitted code.
- Verification results must be authentic.
- Prompt logs must reflect actual interactions.
- AI-generated code must be reviewed before submission.
- Sources and external implementations must be appropriately acknowledged.

A working program is not sufficient evidence of mathematical correctness.

**Final principle: AI generates suggestions; students specify, understand, verify, and take responsibility.**

---

**End of RULES.md — Version 1.0**