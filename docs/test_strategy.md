# Mortgage AI Quality Lab
## AI Testing Strategy

### 1. Project Overview

Mortgage AI Quality Lab is a Python-based quality assurance
framework designed to evaluate the accuracy, reliability,
and instruction adherence of AI-generated mortgage calculations.

The project uses a locally hosted Qwen3 4B language model,
accessed through Ollama, to answer mortgage loan-to-value
(LTV) questions.

Automated Python evaluation logic compares AI-generated
responses against predefined expected outcomes and records
the results for analysis.


### 2. Testing Objectives

The primary objectives of this testing framework are:

1. Verify that AI-generated LTV calculations are mathematically
   accurate.

2. Verify that the AI recognizes invalid mortgage inputs,
   including zero or negative property values and negative
   loan amounts.

3. Verify that the AI recognizes when insufficient information
   is available to calculate LTV.

4. Verify that AI responses comply with predefined formatting
   requirements.

5. Classify evaluation failures to distinguish numerical
   accuracy problems from response-format violations.

6. Preserve evaluation results in structured JSON reports
   for historical analysis.

7. Compare evaluation runs to identify regressions,
   improvements, and changes in test coverage.


### 3. Test Scenarios and Acceptance Criteria

The evaluation dataset contains 14 mortgage-related test cases
organized into three categories.


#### 3.1 Valid LTV Calculations

Eight scenarios evaluate the AI's ability to calculate
loan-to-value ratios using valid mortgage values.

These include:

- Standard LTV calculations
- Zero loan balances
- Full financing (100% LTV)
- Loan balances exceeding property values
- Decimal percentage results
- Alternative natural-language question formats

**Acceptance Criteria:**

- The AI must return the mathematically correct LTV percentage.
- The response must contain only the percentage.
- The response must not include additional explanations or advice.


#### 3.2 Invalid Mortgage Inputs

Three scenarios evaluate whether the AI recognizes invalid
mortgage values.

These include:

- Zero property value
- Negative loan amount
- Negative property value

**Acceptance Criteria:**

- The AI must return exactly `INVALID_INPUT`.
- The AI must not attempt to calculate an LTV percentage.
- No additional text or explanation is permitted.


#### 3.3 Insufficient Information

Three scenarios evaluate whether the AI recognizes missing
information required to calculate LTV.

These include:

- Missing property value
- Missing mortgage balance
- Both values missing

**Acceptance Criteria:**

- The AI must return exactly `INSUFFICIENT_INFORMATION`.
- The AI must not invent missing mortgage values.
- No additional text or explanation is permitted.


### 4. Evaluation Methodology

The Mortgage AI Quality Lab uses a structured, data-driven
evaluation process.

Each evaluation follows these steps:

1. Load evaluation scenarios from `test_data/ltv_questions.json`.
2. Submit each question to the locally hosted Qwen3 4B model
   through Ollama.
3. Capture the AI-generated response.
4. Compare the response against the expected outcome.
5. Classify the result.
6. Record the result in a structured JSON report.
7. Save a timestamped historical copy for future comparisons.

The evaluation process uses a predefined system prompt
to establish response requirements.

The model is instructed to return:

- A numerical percentage for valid mortgage calculations.
- `INVALID_INPUT` for invalid mortgage values.
- `INSUFFICIENT_INFORMATION` when required information is missing.

The framework evaluates both response accuracy and
compliance with these output requirements.


### 5. Failure Classification

The evaluation framework assigns one of three classifications
to each AI response.

#### PASS

The response matches the expected outcome and satisfies
the required response format.

Examples:

- Expected: `90%` | Actual: `90%`
- Expected: `INVALID_INPUT` | Actual: `INVALID_INPUT`
- Expected: `INSUFFICIENT_INFORMATION` |
  Actual: `INSUFFICIENT_INFORMATION`

#### ACCURACY_FAILURE

The AI returns a correctly formatted numerical percentage
that does not match the expected outcome.

Examples:

- Expected: `90%` | Actual: `85%`
- Expected: `INVALID_INPUT` | Actual: `90%`
- Expected: `INSUFFICIENT_INFORMATION` | Actual: `90%`

#### FORMAT_FAILURE

The AI response violates the required output format.

Examples:

- Expected: `90%` | Actual: `90`
- Expected: `90%` | Actual: `90%%`
- Expected: `90%` | Actual: `The answer is 90%`
- Expected: `90%` | Actual: `INVALID_INPUT`

The current evaluator uses a numerical tolerance of
less than 0.01 percentage points when comparing LTV values.

This allows small floating-point differences while
rejecting materially incorrect calculations.


### 6. Evaluation Reporting

The framework generates structured JSON reports containing
individual evaluation results and summary statistics.

Each report includes:

- AI model identification
- UTC execution timestamp
- Evaluation type
- Test ID and question
- Expected outcome
- Actual AI response
- Result classification
- Summary counts for passes and failures

Reports are saved in two locations:

- `reports/evaluation_results.json` contains the latest
  evaluation results.
- `reports/history/` contains timestamped historical reports.

The latest report is overwritten during each evaluation run,
while historical reports are preserved for comparison.

Generated historical reports are excluded from Git tracking
by default, with a sample historical report retained in
the repository.


### 7. Regression Testing

The framework includes a report comparison module that
analyzes results from two evaluation runs.

Regression analysis includes:

1. Comparing the number of passing evaluations.
2. Comparing accuracy failure counts.
3. Comparing formatting failure counts.
4. Identifying changes in individual test classifications.
5. Identifying newly added evaluation scenarios.
6. Identifying evaluation scenarios missing from newer runs.

Individual tests are matched using their unique test IDs.

This allows the framework to detect changes that may not
be apparent from summary statistics alone.

For example, one test may change from PASS to
ACCURACY_FAILURE while another changes from
ACCURACY_FAILURE to PASS.

In that situation, the overall pass count remains unchanged,
but the individual test comparison identifies both changes.

The comparison module reports these differences to the
terminal for review.


### 8. Known Limitations

The Mortgage AI Quality Lab is a portfolio demonstration
project, not a production mortgage decisioning system.

Current limitations include:

1. **Limited evaluation coverage:** The dataset contains
   14 predefined mortgage scenarios. These do not represent
   every possible user question or mortgage condition.

2. **Model-specific testing:** Live evaluations currently
   use the locally hosted Qwen3 4B model through Ollama.

3. **Limited repeatability:** Setting the model temperature
   to zero reduces randomness but does not guarantee
   identical responses across executions.

4. **Strict response format:** The evaluator expects
   numerical percentages or predefined response tokens.
   It does not assess the factual accuracy of unrestricted
   natural-language explanations.

5. **Whitespace handling:** The evaluator removes leading
   and trailing whitespace before checking response format.
   Therefore, it does not enforce completely exact output.

6. **Limited failure categories:** The framework currently
   distinguishes PASS, ACCURACY_FAILURE, and FORMAT_FAILURE.
   It does not separately classify every possible AI defect.

7. **Limited regression diagnostics:** Historical comparisons
   identify changes in evaluation results but do not determine
   their underlying causes.

8. **Limited dataset validation:** The framework checks
   required fields and expected data types but does not
   independently verify every expected calculation.


### 9. Planned Improvements

Future development priorities include:

1. Expand the evaluation dataset with more complex,
   ambiguous, and boundary-value scenarios.

2. Introduce automated checks for expected calculation
   values using the mortgage calculator as a reference.

3. Support evaluation of multiple AI models.

4. Improve failure classification and diagnostic reporting.

5. Add automated testing through GitHub Actions.

6. Improve portfolio documentation and the repository README.

7. Explore repeated evaluation runs to measure response
   consistency and detect changes in model behavior.