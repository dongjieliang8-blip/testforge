# TestForge - Intelligent Test Generation & Mutation Testing Pipeline

## Overview

TestForge is a multi-agent AI system for intelligent test generation and mutation testing. It automates the entire testing lifecycle — from code analysis to test generation, mutation testing, and quality reporting — using a 5-agent collaborative pipeline.

## Architecture

```
Source Code
    │
    ▼
┌─────────────────┐
│  Analyzer Agent │ ──► Parse code, extract signatures, identify testable units
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│ Generator Agent │ ──► Generate unit/integration/edge/property-based tests
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│  Mutator Agent  │ ──► Create mutation variants (boundary, operator, deletion)
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│  Validator Agent│ ──► Run tests, validate mutation score, check coverage
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│  Reporter Agent │ ──► Generate reports, coverage analysis, improvement suggestions
└─────────────────┘
```

## Agents

| Agent | Responsibility |
|-------|---------------|
| **Analyzer Agent** | Parses source code, extracts function signatures, identifies testable units, analyzes dependencies |
| **Generator Agent** | Generates comprehensive test cases: unit tests, integration tests, edge cases, boundary values, property-based tests |
| **Mutator Agent** | Creates mutation variants: boundary mutations, operator mutations, statement deletions to test test quality |
| **Validator Agent** | Runs generated tests, validates mutation score, checks coverage metrics |
| **Reporter Agent** | Generates test reports with coverage analysis, mutation scores, improvement suggestions |

## Quick Start

```bash
# Install dependencies
pip install -r requirements.txt

# Set up environment
cp .env.example .env
# Edit .env with your API key

# Run the pipeline
cd src
python main.py --source path/to/your/code
```

## Configuration

Edit `.env` to configure:

```env
MIMO_BASE_URL=https://token-plan-cn.xiaomimimo.com/v1
MIMO_API_KEY=your_api_key_here
```

## Features

- **Automated Test Generation**: Generates comprehensive test suites from source code
- **Mutation Testing**: Creates and evaluates code mutations to assess test quality
- **Coverage Analysis**: Measures line, branch, and function coverage
- **Quality Scoring**: Mutation score and test effectiveness metrics
- **Improvement Suggestions**: AI-powered recommendations for test enhancement
- **Multi-language Support**: Python (extensible to other languages)

## Project Structure

```
testforge/
├── README.md               # Project documentation
├── requirements.txt        # Python dependencies
├── .env.example           # Environment variables template
├── src/
│   ├── __init__.py
│   ├── main.py            # Pipeline orchestrator
│   ├── analyzer_agent.py  # Code analysis agent
│   ├── generator_agent.py # Test generation agent
│   ├── mutator_agent.py   # Mutation testing agent
│   ├── validator_agent.py # Test validation agent
│   ├── reporter_agent.py  # Report generation agent
│   └── config.py          # Configuration management
├── demo/
│   ├── demo_run.py        # Demo script
│   └── sample_code/       # Sample code for testing
├── tests/
│   ├── test_analyzer.py
│   ├── test_generator.py
│   ├── test_mutator.py
│   ├── test_validator.py
│   └── test_reporter.py
└── 项目描述.txt            # Project description (Chinese)
```

## Token & Resource Usage

- **Model**: Mimo API (via token-plan-cn.xiaomimimo.com)
- **Estimated tokens per pipeline run**: ~15,000-25,000 tokens
- **5 agents running sequentially**: Each agent makes 1-2 API calls
- **Resource efficiency**: Optimized prompts, minimal redundancy between agents

## License

MIT License
