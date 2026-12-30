# Mortgage AI Quality Lab

A Python-based AI Quality Assurance portfolio project focused on evaluating the accuracy, reliability, and instruction adherence of AI-generated mortgage calculations.

## Project Overview

Mortgage AI Quality Lab is an automated evaluation framework that tests how a locally hosted language model responds to mortgage loan-to-value (LTV) questions.

The project uses Qwen3 4B through Ollama and evaluates AI-generated responses against predefined expected outcomes.

The framework supports:

- Mathematical accuracy validation
- Invalid-input testing
- Insufficient-information detection
- Response-format validation
- Automated failure classification
- JSON evaluation reporting
- Historical evaluation comparisons
- Regression and test-coverage change detection

The project demonstrates practical AI quality engineering techniques rather than serving as a production mortgage application.

## Technology Stack

- Python
- pytest
- Ollama
- Qwen3 4B
- JSON
- Git and GitHub
- Visual Studio Code

## Evaluation Coverage

The current dataset contains 14 mortgage evaluation scenarios.

| Category | Scenarios | Expected Behavior |
|---|---:|---|
| Valid LTV calculations | 8 | Return correct percentage |
| Invalid mortgage inputs | 3 | Return `INVALID_INPUT` |
| Insufficient information | 3 | Return `INSUFFICIENT_INFORMATION` |

The framework evaluates both numerical accuracy and compliance with predefined response requirements.

## Getting Started

### Prerequisites

- Python 3.15.2
- Git
- Ollama installed locally
- Qwen3 4B model downloaded through Ollama

### Installation

Clone the repository:

```powershell
git clone https://github.com/MichaelCKnudsen/mortgage-ai-quality-lab.git
```

Navigate into the project:

```powershell
cd mortgage-ai-quality-lab
```

Create a Python virtual environment:

```powershell
python -m venv .venv
```

Activate the environment in PowerShell:

```powershell
.\.venv\Scripts\Activate.ps1
```

Install the Python dependencies:

```powershell
python -m pip install -r requirements.txt
```

### Local AI Setup

Install Ollama separately, then download the model:

```powershell
ollama pull qwen3:4b
```

The local Ollama service must be running before executing
live AI evaluations.

The automated pytest tests can be run without making
live requests to the AI model.

## Automated Testing

The project includes 37 automated pytest tests covering:

- Mortgage calculation accuracy
- Invalid-input handling
- Evaluation dataset validation
- AI response evaluation
- Failure classification
- JSON report generation
- Historical report comparison
- Regression detection

Run the automated tests from the project root:

```powershell
python -m pytest -v
```

These tests validate the Python application and evaluation framework using controlled test inputs.

## AI Evaluation

The evaluation runner submits mortgage questions to the locally hosted Qwen3 4B model through Ollama.

Run the evaluation from the project root:

```powershell
python .\app\evaluation_runner.py
```

The framework records:

- Test ID
- Question
- Expected outcome
- Actual AI response
- Result classification

## Evaluation Reporting

The latest evaluation results are saved to:

`reports/evaluation_results.json`

Timestamped historical reports are saved under:

`reports/history/`

Compare historical evaluation reports using:

```powershell
python .\app\report_comparator.py
```

The comparator identifies:

- Changes in passing evaluations
- Changes in accuracy failures
- Changes in formatting failures
- Individual test classification changes
- Newly added evaluation scenarios
- Missing evaluation scenarios

## Latest Evaluation Results

The latest verified evaluation run completed with:

- **14 evaluation scenarios**
- **14 passing responses**
- **0 accuracy failures**
- **0 formatting failures**

These results describe one evaluation run and do not establish the model's overall reliability.

## Testing Strategy

Detailed testing objectives, acceptance criteria, evaluation methodology, failure classifications, and known limitations are documented in:

[AI Testing Strategy](docs/test_strategy.md)

## Project Limitations

This project is a portfolio demonstration and is not intended for production mortgage decisions.

Current limitations include:

- A relatively small evaluation dataset
- Testing focused on one local AI model
- Limited failure classification categories
- Strict response-format requirements
- No guarantee of identical AI responses across runs
- No automated determination of regression root causes

## Planned Improvements

- Expand evaluation coverage
- Add automated expected-value verification
- Evaluate additional AI models
- Improve failure diagnostics
- Integrate GitHub Actions
- Measure response consistency across repeated runs

## Data Privacy

All mortgage scenarios use fictional test data.

No customer lending data, or employer-owned code is included.