"""
Reporter Agent - Test Report Generation

Generates comprehensive test reports with coverage analysis, mutation scores,
and improvement suggestions.
"""

import os
import json
from datetime import datetime
from dataclasses import dataclass, field
from typing import List, Dict, Any, Optional
from openai import OpenAI
from config import get_config, TestForgeConfig
from analyzer_agent import AnalysisResult
from generator_agent import TestSuite
from mutator_agent import MutationResult
from validator_agent import ValidationResult


@dataclass
class TestReport:
    """Complete test report."""
    title: str
    timestamp: str
    source_file: str
    summary: str
    analysis_summary: str
    test_generation_stats: Dict[str, Any]
    validation_stats: Dict[str, Any]
    coverage_report: str
    mutation_report: str
    issues: List[str]
    recommendations: List[str]
    detailed_report: str
    markdown_report: str


class ReporterAgent:
    """
    Reporter Agent - Generates comprehensive test reports.

    This agent:
    - Compiles all pipeline results
    - Generates coverage reports
    - Creates mutation testing reports
    - Provides improvement suggestions
    - Outputs both JSON and Markdown formats
    """

    def __init__(self, config: Optional[TestForgeConfig] = None):
        self.config = config or get_config()
        self.client = OpenAI(
            base_url=self.config.mimo.base_url,
            api_key=self.config.mimo.api_key
        )

    def generate_report(
        self,
        analysis: AnalysisResult,
        test_suite: TestSuite,
        validation: ValidationResult,
        mutation_result: Optional[MutationResult] = None
    ) -> TestReport:
        """
        Generate a comprehensive test report.

        Args:
            analysis: Code analysis results
            test_suite: Generated test suite
            validation: Validation results
            mutation_result: Mutation testing results

        Returns:
            TestReport with all details
        """
        timestamp = datetime.now().isoformat()

        # Generate summary using AI
        summary = self._generate_summary(analysis, test_suite, validation)

        # Generate coverage report
        coverage_report = self._generate_coverage_report(validation.coverage)

        # Generate mutation report
        mutation_report = self._generate_mutation_report(mutation_result)

        # Compile issues and recommendations
        issues = validation.issues
        recommendations = validation.recommendations

        # Generate detailed analysis
        detailed_report = self._generate_detailed_analysis(
            analysis, test_suite, validation, mutation_result
        )

        # Generate Markdown report
        markdown_report = self._generate_markdown_report(
            analysis, test_suite, validation, mutation_result,
            summary, coverage_report, mutation_report,
            issues, recommendations
        )

        report = TestReport(
            title=f"Test Report - {analysis.file_path}",
            timestamp=timestamp,
            source_file=analysis.file_path,
            summary=summary,
            analysis_summary=analysis.summary,
            test_generation_stats={
                "total_tests": test_suite.total_tests,
                "estimated_coverage": test_suite.estimated_coverage,
                "test_types": self._count_test_types(test_suite)
            },
            validation_stats={
                "passed": validation.tests_passed,
                "failed": validation.tests_failed,
                "errors": validation.tests_errors,
                "execution_time": validation.execution_time
            },
            coverage_report=coverage_report,
            mutation_report=mutation_report,
            issues=issues,
            recommendations=recommendations,
            detailed_report=detailed_report,
            markdown_report=markdown_report
        )

        # Save report
        self._save_report(report)

        return report

    def _generate_summary(
        self,
        analysis: AnalysisResult,
        test_suite: TestSuite,
        validation: ValidationResult
    ) -> str:
        """Generate an AI summary of the test results."""
        prompt = f"""Summarize the following test results:

Source: {analysis.file_path}
Functions analyzed: {len(analysis.functions)}
Classes analyzed: {len(analysis.classes)}
Testable units: {len(analysis.testable_units)}

Tests generated: {test_suite.total_tests}
Tests passed: {validation.tests_passed}
Tests failed: {validation.tests_failed}

Coverage: {validation.coverage.line_coverage:.1f}%

Provide a concise 2-3 sentence summary of the test quality and key findings."""

        try:
            response = self.client.chat.completions.create(
                model=self.config.mimo.model,
                messages=[
                    {
                        "role": "system",
                        "content": "You are a test report expert. Provide concise summaries."
                    },
                    {"role": "user", "content": prompt}
                ],
                temperature=self.config.mimo.temperature,
                max_tokens=200
            )
            return response.choices[0].message.content
        except Exception as e:
            return f"Summary generation failed: {str(e)}"

    def _generate_coverage_report(self, coverage: Any) -> str:
        """Generate a detailed coverage report."""
        report = f"""
## Coverage Report

### Line Coverage
- Covered: {coverage.covered_lines}/{coverage.total_lines}
- Percentage: {coverage.line_coverage:.1f}%

### Branch Coverage
- Covered: {coverage.covered_branches}/{coverage.total_branches}
- Percentage: {coverage.branch_coverage:.1f}%

### Function Coverage
- Percentage: {coverage.function_coverage:.1f}%
"""
        return report

    def _generate_mutation_report(self, mutation_result: Optional[MutationResult]) -> str:
        """Generate mutation testing report."""
        if not mutation_result:
            return "Mutation testing was not performed."

        report = f"""
## Mutation Testing Report

### Summary
- Total Mutations: {mutation_result.total_mutations}
- Killed: {mutation_result.killed_mutations}
- Survived: {mutation_result.survived_mutations}
- Mutation Score: {mutation_result.mutation_score:.1f}%

### Mutation Details
"""
        for detail in mutation_result.mutation_details[:10]:
            status = "KILLED" if detail["killed"] else "SURVIVED"
            report += f"- [{status}] Line {detail['line']}: {detail['description']}\n"

        return report

    def _count_test_types(self, test_suite: TestSuite) -> Dict[str, int]:
        """Count tests by type."""
        counts = {}
        for test in test_suite.test_cases:
            counts[test.test_type] = counts.get(test.test_type, 0) + 1
        return counts

    def _generate_detailed_analysis(
        self,
        analysis: AnalysisResult,
        test_suite: TestSuite,
        validation: ValidationResult,
        mutation_result: Optional[MutationResult]
    ) -> str:
        """Generate detailed analysis using AI."""
        prompt = f"""Provide detailed analysis of the test suite:

Source Analysis:
- Functions: {[f.name for f in analysis.functions]}
- Complexity scores: {[f.complexity for f in analysis.functions]}

Test Suite:
- Total tests: {test_suite.total_tests}
- Test types: {self._count_test_types(test_suite)}

Validation:
- Passed: {validation.tests_passed}/{validation.total_tests}
- Line coverage: {validation.coverage.line_coverage:.1f}%
- Branch coverage: {validation.coverage.branch_coverage:.1f}%

{f'Mutation Score: {mutation_result.mutation_score:.1f}%' if mutation_result else 'No mutation testing'}

Provide:
1. Strengths of the test suite
2. Weaknesses and gaps
3. Priority improvements
4. Risk assessment"""

        try:
            response = self.client.chat.completions.create(
                model=self.config.mimo.model,
                messages=[
                    {
                        "role": "system",
                        "content": "You are a test quality expert. Provide actionable analysis."
                    },
                    {"role": "user", "content": prompt}
                ],
                temperature=self.config.mimo.temperature,
                max_tokens=1500
            )
            return response.choices[0].message.content
        except Exception as e:
            return f"Detailed analysis failed: {str(e)}"

    def _generate_markdown_report(
        self,
        analysis: AnalysisResult,
        test_suite: TestSuite,
        validation: ValidationResult,
        mutation_result: Optional[MutationResult],
        summary: str,
        coverage_report: str,
        mutation_report: str,
        issues: List[str],
        recommendations: List[str]
    ) -> str:
        """Generate a complete Markdown report."""
        report = f"""# Test Report - {analysis.file_path}

Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}

## Summary

{summary}

## Code Analysis

- **File**: {analysis.file_path}
- **Functions**: {len(analysis.functions)}
- **Classes**: {len(analysis.classes)}
- **Testable Units**: {len(analysis.testable_units)}

### Functions Analyzed
"""
        for func in analysis.functions:
            report += f"- `{func.name}` (complexity: {func.complexity})\n"

        report += f"""

## Test Generation

- **Total Tests Generated**: {test_suite.total_tests}
- **Estimated Coverage**: {test_suite.estimated_coverage}

### Test Types
"""
        test_types = self._count_test_types(test_suite)
        for test_type, count in test_types.items():
            report += f"- {test_type}: {count}\n"

        report += f"""

## Validation Results

- **Passed**: {validation.tests_passed}
- **Failed**: {validation.tests_failed}
- **Errors**: {validation.tests_errors}
- **Execution Time**: {validation.execution_time:.2f}s

{coverage_report}

{mutation_report}

## Issues Found
"""
        for issue in issues:
            report += f"- {issue}\n"

        if not issues:
            report += "- No issues found\n"

        report += f"""

## Recommendations
"""
        for rec in recommendations:
            report += f"- {rec}\n"

        report += f"""

## Detailed Analysis

{validation.recommendations[0] if validation.recommendations else 'No recommendations'}

---
*Generated by TestForge - Intelligent Test Generation & Mutation Testing Pipeline*
"""
        return report

    def _save_report(self, report: TestReport):
        """Save the report to files."""
        output_dir = self.config.pipeline.output_dir
        os.makedirs(output_dir, exist_ok=True)

        # Save Markdown report
        md_path = os.path.join(output_dir, f"test_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.md")
        with open(md_path, "w", encoding="utf-8") as f:
            f.write(report.markdown_report)

        # Save JSON report
        json_path = os.path.join(output_dir, f"test_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json")
        json_data = {
            "title": report.title,
            "timestamp": report.timestamp,
            "source_file": report.source_file,
            "summary": report.summary,
            "test_generation_stats": report.test_generation_stats,
            "validation_stats": report.validation_stats,
            "issues": report.issues,
            "recommendations": report.recommendations
        }
        with open(json_path, "w", encoding="utf-8") as f:
            json.dump(json_data, f, indent=2)

        print(f"Reports saved to:")
        print(f"  Markdown: {md_path}")
        print(f"  JSON: {json_path}")
