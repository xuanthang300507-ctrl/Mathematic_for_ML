# A6 — Risk Analysis and Mitigation
## Vibe Coding Risks in Mathematics for Machine Learning

**Project:** Mathematics for Machine Learning with Python and Vibe Coding  
**Document:** A6 — Risk Management  
**Version:** 1.0  
**Related documents:** `flow.mmd`, `RULES.md`, `prompt_templates.md`, `checklist.md`  
**Scope:** A7 Pilot and Chapters 1–6

---

## 1. Purpose

This document identifies mathematical, numerical, programming, and verification risks when using AI-assisted Vibe Coding.

The primary objective is to prevent incorrect AI-generated implementations from being accepted without sufficient mathematical understanding and independent verification.

Each risk is documented using:

- Risk description.
- Mathematical or programming example.
- Potential consequences.
- Detection method.
- Prevention and mitigation.
- Relevant Quality Gate.

The proposed risks are preventive assessments, not claims that these errors have already occurred in the project.

## 2. Risk Assessment Method

Risk levels are assessed qualitatively using two factors:

**Likelihood (L)**

- Low: Unlikely under normal conditions.
- Medium: May occur in common implementations.
- High: Likely without appropriate controls.

**Impact (I)**

- Low: Minor inconvenience or easily corrected issue.
- Medium: Incorrect intermediate results or additional debugging effort.
- High: Incorrect mathematical conclusions, invalid model results, or serious assessment risks.

Overall risk priority is determined by the combination of likelihood and impact.

These ratings are preliminary judgments and should be reviewed after actual experiments.

## 3. Risk Register

| ID | Risk | Likelihood | Impact | Priority |
|---|---|---|---|---|
| R01 | Incorrect mathematical formulas | High | High | Critical |
| R02 | Matrix dimension and broadcasting errors | High | High | Critical |
| R03 | Numerical instability | High | High | Critical |
| R04 | Hallucinated or inappropriate APIs | Medium | Medium | Moderate |
| R05 | Weak or circular AI-generated tests | High | High | Critical |
| R06 | Data leakage in ML estimation | Medium | High | High |
| R07 | Incorrect handling of edge cases | High | High | Critical |
| R08 | Incorrect convergence or optimization behavior | Medium | High | High |
| R09 | Violation of manual implementation requirements | Medium | High | High |
| R10 | Unverified dependencies and non-reproducible results | Medium | Medium | Moderate |

---

## 4. Detailed Risk Analysis

### R01 — Incorrect Mathematical Formulas

**Description**

AI may generate code based on an incorrect mathematical formula, even when the program executes successfully.

**Example — Chapter 3: Matrix Calculus**

Given:

\[
f(x)=x^TAx
\]

The correct gradient for a general real matrix A is:

\[
\nabla f(x)=(A+A^T)x
\]

AI may incorrectly return:

\[
\nabla f(x)=2Ax
\]

The second formula is generally valid only when A is symmetric.

**Consequences**

- Incorrect gradients.
- Incorrect Hessians.
- Wrong optimization directions.
- Invalid conclusions in downstream ML algorithms.

**Detection**

- Derive formulas manually.
- Compare with numerical differentiation.
- Use non-symmetric matrices in test cases.
- Compare symbolic expressions with SymPy where appropriate.

**Mitigation**

- Require formula explanations before generating code.
- Document assumptions in `spec.md`.
- Establish analytical or numerical oracles.
- Verify derivatives using finite differences.

**Quality Gates:** Gate 1, Gate 2, Gate 3.

---

### R02 — Matrix Dimension and Broadcasting Errors

**Description**

AI may confuse matrix multiplication with element-wise multiplication or generate code that silently relies on NumPy broadcasting.

**Example — Chapter 1**

For matrices:

\[
A,B\in\mathbb{R}^{2\times2}
\]

The operations:

```python
A * B
A @ B
```

represent different mathematical operations.

- `A * B`: element-wise multiplication.
- `A @ B`: matrix multiplication.

Additionally, broadcasting may produce a valid NumPy array even when the intended mathematical operation is invalid.

**Consequences**

- Incorrect matrix results.
- Silent mathematical errors.
- Incorrect predictions or parameter updates.

**Detection**

- Verify matrix dimensions.
- Compare with manually calculated examples.
- Test incompatible shapes.
- Check the defining mathematical formula.

**Mitigation**

- Document all expected shapes.
- Validate dimensions explicitly.
- Use meaningful variable names.
- In Chapter 1, implement matrix multiplication using the required formula and loops rather than the prohibited built-in multiplication operators.

**Quality Gates:** Gate 1, Gate 2, Gate 3.

---

### R03 — Numerical Instability

**Description**

AI-generated code may implement a mathematically correct formula using a numerically unstable algorithm.

**Example — Chapter 1**

During Gauss–Jordan elimination, dividing by a very small pivot can amplify floating-point errors.

A matrix may be theoretically invertible but numerically difficult to process because of poor conditioning.

**Consequences**

- Large floating-point errors.
- Inaccurate inverse matrices.
- Incorrect numerical rank decisions.
- Unreliable downstream calculations.

**Detection**

- Test singular and nearly singular matrices.
- Compute residual errors such as:

\[
\|AA^{-1}-I\|
\]

- Compare results with NumPy.
- Examine condition numbers when appropriate.

**Mitigation**

- Implement partial pivoting.
- Avoid exact zero comparisons for floating-point pivots.
- Choose and document numerical tolerances.
- Test matrices with different conditioning.
- Report limitations for ill-conditioned problems.

**Quality Gates:** Gate 2, Gate 3.

---

### R04 — Hallucinated or Inappropriate APIs

**Description**

AI may suggest non-existent functions, incorrect arguments, outdated library APIs, or functions unsuitable for the assignment.

**Example**

AI may recommend an unsupported NumPy function for a required algorithm or incorrectly describe an API parameter.

**Consequences**

- Runtime errors.
- Dependency problems.
- Time wasted debugging non-existent features.
- Violations of library restrictions.

**Detection**

- Check official documentation.
- Inspect the installed library version.
- Run minimal executable examples.
- Verify function signatures.

**Mitigation**

- Restrict AI to approved libraries.
- Require explicit library imports.
- Verify API usage before integration.
- Document the Python and dependency environment.
- Reject ready-made implementations when manual algorithms are required.

**Quality Gates:** Gate 2, Gate 3.

---

### R05 — Weak or Circular AI-Generated Tests

**Description**

AI may generate tests that only verify superficial properties or use the same implementation to compute both actual and expected outputs.

**Example — Chapter 1**

A weak test:

```python
assert inverse_gj(A).shape == A.shape
```

This verifies only the output shape, not mathematical correctness.

A stronger test checks:

```python
assert np.allclose(
    A @ inverse_gj(A),
    np.eye(A.shape[0]),
    atol=1e-8,
)
```

The stronger test verifies a mathematical property.

**Consequences**

- Incorrect implementations may pass all tests.
- False confidence in the code.
- Undetected mathematical errors.

**Detection**

- Review test expectations independently.
- Check whether tests verify mathematical invariants.
- Include analytical test cases and boundary cases.
- Check whether an incorrect implementation would fail the test.

**Mitigation**

- Establish independent oracles before code generation.
- Use known mathematical results.
- Compare against permitted reference libraries.
- Include property-based and boundary-oriented test cases where appropriate.
- Review AI-generated tests manually.

**Quality Gates:** Gate 1, Gate 3.

---

### R06 — Data Leakage in Machine Learning Estimation

**Description**

AI may generate a machine learning pipeline that improperly uses information from validation or test data during training.

**Example — Chapters 4 and 6**

When standardizing a dataset, computing the mean and standard deviation using the full dataset before splitting can introduce information from the test set into training.

**Consequences**

- Overly optimistic evaluation scores.
- Misleading estimates of model performance.
- Invalid comparisons between algorithms.
- Reduced reliability on unseen data.

**Detection**

- Inspect the data processing order.
- Check which dataset is used to estimate preprocessing parameters.
- Verify that evaluation data are excluded from training operations.

**Mitigation**

- Separate training and evaluation data before fitting preprocessing transformations.
- Fit preprocessing parameters on training data only.
- Reuse the learned transformation on validation/test data.
- Document data processing steps.
- Verify the evaluation pipeline independently.

**Quality Gates:** Gate 1, Gate 2, Gate 3.

---

### R07 — Incorrect Handling of Edge Cases

**Description**

AI may generate implementations that work for normal inputs but fail on singular, empty, degenerate, or invalid inputs.

**Example — Chapter 2**

The Gram–Schmidt procedure may divide by zero when processing a vector that becomes zero after subtracting its projections onto previously constructed vectors.

This can happen when the input vectors are linearly dependent.

**Consequences**

- Division by zero.
- NaN or infinite outputs.
- Incorrect orthogonal bases.
- Unexpected runtime failures.

**Detection**

Test:

- Linearly dependent vectors.
- Zero vectors.
- Singular matrices.
- Incompatible dimensions.
- Degenerate input cases.

**Mitigation**

- Document mathematical domain restrictions.
- Validate inputs before computation.
- Introduce appropriate numerical thresholds.
- Raise informative exceptions when assumptions fail.
- Include mandatory edge-case tests.

**Quality Gates:** Gate 1, Gate 3.

---

### R08 — Incorrect Optimization Convergence

**Description**

AI may generate an optimization algorithm that uses an inappropriate learning rate, stopping condition, or update rule.

**Example — Chapter 5**

Gradient descent:

\[
x_{k+1}=x_k-\alpha\nabla f(x_k)
\]

For a convex quadratic function, a learning rate that is too large may cause oscillation or divergence.

**Consequences**

- Failure to converge.
- Increasing loss.
- Incorrect estimated parameters.
- Excessive computation.

**Detection**

- Monitor objective function values.
- Plot convergence curves.
- Check gradient norms.
- Compare against analytical optima or permitted reference optimizers.
- Test different learning rates.

**Mitigation**

- Validate update formulas.
- Set a maximum iteration count.
- Use appropriate stopping criteria.
- Implement backtracking line search when required.
- Compare fixed, decreasing, and backtracking step sizes.
- Record non-convergence instead of claiming success.

**Quality Gates:** Gate 2, Gate 3.

---

### R09 — Violating Manual Implementation Requirements

**Description**

AI may replace a required mathematical algorithm with an existing library function, producing correct outputs but failing the learning objectives.

**Example — Chapter 1**

The assignment requires implementing Gauss–Jordan inversion manually.

Using:

```python
np.linalg.inv(A)
```

as the main implementation would violate the requirement.

However, using the same function as an independent oracle in tests is permitted.

**Consequences**

- Incomplete assignment requirements.
- Students cannot explain the intended algorithm.
- Lower assessment results.
- Weak evidence of mathematical understanding.

**Detection**

- Review all imports and library calls.
- Compare the implementation with `RULES.md`.
- Inspect whether the required algorithm is actually implemented.
- Require an oral explanation of the code.

**Mitigation**

- Specify prohibited operations in advance.
- Keep implementation code separate from oracle code.
- Review code before accepting it.
- Require algorithm-level explanations and pseudocode.

**Quality Gates:** Gate 1, Gate 2, Gate 3.

---

### R10 — Non-Reproducible Results and Dependency Problems

**Description**

Different Python environments, library versions, or random seeds may cause inconsistent results across group members.

**Example — Chapters 4 and 6**

Monte Carlo simulations may produce different estimates when the random seed is uncontrolled.

Different dependency versions may also produce compatibility or numerical differences.

**Consequences**

- Inconsistent test outcomes.
- Difficult debugging.
- Problems when integrating group contributions.
- Inability to reproduce reported results.

**Detection**

- Compare Python and dependency versions.
- Repeat experiments using fixed seeds.
- Run tests on another group member's environment.
- Check whether documented setup commands work.

**Mitigation**

- Maintain a shared `requirements.txt`.
- Record dependency versions after validation.
- Use `np.random.default_rng(seed)` for reproducible experiments.
- Document execution instructions in `README.md`.
- Run a common pytest command from the project root.
- Preserve the Git commit associated with reported results.

**Quality Gates:** Gate 1, Gate 3.

---

## 5. Risk Control Throughout the Workflow

| Workflow Stage | Primary Risks | Required Controls |
|---|---|---|
| Specification | R01, R02, R09 | Formula, dimensions, assumptions, restrictions |
| Oracle Definition | R01, R05 | Independent expected results |
| Prompt Design | R04, R09 | Clear context and library constraints |
| Code Generation | R02, R03, R07 | Incremental implementation and validation |
| Code Understanding | R01, R08 | Mathematical explanations |
| Verification | R03, R05, R06, R10 | Independent tests and numerical checks |
| Debugging | R04, R07, R08 | Reproducible failures and regression tests |
| Refactoring | R02, R03, R09 | Preserve algorithms and rerun tests |
| Reflection | All risks | Document observed issues and lessons |

## 6. Risk Response Procedure

When a suspected risk becomes an actual issue:

1. Identify the risk ID.
2. Record the input or conditions that triggered the problem.
3. Record the expected and actual behavior.
4. Identify the relevant mathematical or programming error.
5. Determine which Quality Gate failed.
6. Correct the specification, prompt, algorithm, or test as appropriate.
7. Run verification and regression tests.
8. Record the result and remaining limitations.

Do not modify expected test results merely to hide an incorrect implementation.

## 7. Risk Review and Evidence

During implementation, each chapter should record actual issues using the following format:

**Issue ID:** [identifier]  
**Risk ID:** [R01–R10]  
**Chapter:** [chapter number]  
**Affected function:** [function name]  
**Description:** [observed problem]  
**Expected result:** [oracle result]  
**Actual result:** [observed output]  
**Root cause:** [identified cause]  
**Correction:** [implemented change]  
**Verification:** [test command and observed result]  
**Status:** [Open / Resolved / Unverified]

These records will support the final Prompt Log and reflection report.

## 8. Conclusion

AI-assisted Vibe Coding introduces risks that cannot be eliminated by successful program execution alone.

A controlled workflow requires:

- Explicit mathematical specifications.
- Independent verification oracles.
- Strict library usage rules.
- Meaningful automated tests.
- Numerical stability analysis.
- Reproducible execution environments.
- Student understanding and responsibility.

The risk controls in this document are preventive measures. Their effectiveness must be evaluated through actual implementation and testing during the pilot and subsequent chapters.

**End of A6 — Risk Analysis and Mitigation v1.0**