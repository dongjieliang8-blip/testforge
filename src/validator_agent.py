"""
Validator Agent - Test Validation & Coverage Analysis

Runs generated tests, validates mutation scores, and checks coverage metrics.
"""

import os
import subprocess
import json
from dataclasses import dataclass, field
from typing import List, Dict, Any, Optional
from openai import OpenAI
from config import get_config, TestForgeConfig
from generator_agent import TestSuite
from mutator_agent import Mutation, MutationResult


@dataclass
class CoverageMetrics:
    """Code coverage metrics."""
    line_coverage: float
    branch_coverage: float
    function_coverage: float
    total_lines: int
    covered_lines: int
    total_branches: int
    covered_branches: int


@dataclass
class ValidationResult:
    """Result of test validation."""
    test_suite_name: str
    tests_passed: int
    tests_failed: int
    tests_errors: int
    total_tests: int
    execution_time: float
    coverage: CoverageMetrics
    mutation_result: Optional[MutationResult]
    issues: List[str]
    recommendations: List[str]


class ValidatorAgent:
    """
    Validator Agent - Runs and validates tests.

    This agent:
    - Executes generated tests
    - Measures code coverage
    - Validates mutation scores
    - Identifies test issues
    - Provides recommendations
    """

    def __init__(self, config: Optional[TestForgeConfig] = None):
        self.config = config or get_config()
        self.client = OpenAI(
            base_url=self.config.mimo.base_url,
            api_key=self.config.mimo.api_key
        )

    def validate(
        self,
        test_suite: TestSuite,
        source_file: str,
        mutations: Optional[List[Mutation]] = None
    ) -> ValidationResult:
        """
        Validate the generated test suite.

        Args:
            test_suite: Generated tests from GeneratorAgent
            source_file: Original source file path
            mutations: Mutations created by MutatorAgent

        Returns:
            ValidationResult with validation details
        """
        # Run tests and collect results
        test_results = self._run_tests(test_suite, source_file)

        # Measure coverage
        coverage = self._measure_coverage(source_file)

        # Run mutation testing if mutations provided
        mutation_result = None
        if mutations:
            mutation_result = self._run_mutation_tests(
                source_file, mutations, test_suite
            )

        # Identify issues
        issues = self._identify_issues(test_results, coverage, mutation_result)

        # Generate recommendations
        recommendations = self._generate_recommendations(
            test_results, coverage, mutation_result, issues
        )

        return ValidationResult(
            test_suite_name=test_suite.module_name,
            tests_passed=test_results.get("passed", 0),
            tests_failed=test_results.get("failed", 0),
            tests_errors=test_results.get("errors", 0),
            total_tests=test_suite.total_tests,
            execution_time=test_results.get("execution_time", 0),
            coverage=coverage,
            mutation_result=mutation_result,
            issues=issues,
            recommendations=recommendations
        )

    def _run_tests(self, test_suite: TestSuite, source_file: str) -> Dict[str, Any]:
        """Execute the test suite and collect results."""
        results = {
            "passed": 0,
            "failed": 0,
            "errors": 0,
            "execution_time": 0,
            "details": []
        }

        # Create temporary test file
        test_file = self._create_test_file(test_suite)

        try:
            # Run pytest
            cmd = [
                "python", "-m", "pytest",
                test_file,
                "-v",
                "--tb=short",
                "--json-report",
                f"--json-report-file={test_file}.report.json"
            ]

            proc = subprocess.run(
                cmd,
                capture_output=True,
                text=True,
                timeout=self.config.pipeline.timeout
            )

            results["execution_time"] = proc.returncode

            # Parse results
            if os.path.exists(f"{test_file}.report.json"):
                with open(f"{test_file}.report.json", "r") as f:
                    report = json.load(f)

                results["passed"] = report.get("summary", {}).get("passed", 0)
                results["failed"] = report.get("summary", {}).get("failed", 0)
                results["errors"] = report.get("summary", {}).get("error", 0)
                results["details"] = report.get("tests", [])

        except subprocess.TimeoutExpired:
            results["errors"] = test_suite.total_tests
            results["details"] = [{"error": "Test execution timed out"}]
        except Exception as e:
            results["errors"] = test_suite.total_tests
            results["details"] = [{"error": str(e)}]
        finally:
            # Cleanup
            if os.path.exists(test_file):
                os.remove(test_file)
            if os.path.exists(f"{test_file}.report.json"):
                os.remove(f"{test_file}.report.json")

        return results

    def _create_test_file(self, test_suite: TestSuite) -> str:
        """Create a temporary test file from the test suite."""
        test_content = "\n".join(test_suite.imports) + "\n\n"
        test_content += test_suite.setup_code + "\n\n"

        for test_case in test_suite.test_cases:
            test_content += test_case.test_code + "\n\n"

        # Write to temporary file
        test_file = os.path.join(
            self.config.pipeline.output_dir,
            f"test_{test_suite.module_name}.py"
        )

        os.makedirs(os.path.dirname(test_file), exist_ok=True)

        with open(test_file, "w", encoding="utf-8") as f:
            f.write(test_content)

        return test_file

    def _measure_coverage(self, source_file: str) -> CoverageMetrics:
        """Measure code coverage using coverage.py."""
        try:
            # Run coverage
            cmd = [
                "python", "-m", "coverage", "run",
                "--source", source_file,
                "-m", "pytest", source_file
            ]

            subprocess.run(cmd, capture_output=True, timeout=60)

            # Get coverage report
            cmd = [
                "python", "-m", "coverage", "json",
                "-o", f"{source_file}.coverage.json"
            ]
            subprocess.run(cmd, capture_output=True)

            # Parse coverage
            if os.path.exists(f"{source_file}.coverage.json"):
                with open(f"{source_file}.coverage.json", "r") as f:
                    cov_data = json.load(f)

                total = cov_data.get("totals", {})
                return CoverageMetrics(
                    line_coverage=total.get("percent_covered", 0),
                    branch_coverage=total.get("percent_covered_display", 0),
                    function_coverage=0,
                    total_lines=total.get("num_statements", 0),
                    covered_lines=int(total.get("num_statements", 0) * total.get("percent_covered", 0) / 100),
                    total_branches=0,
                    covered_branches=0
                )

        except Exception as e:
            print(f"Coverage measurement failed: {e}")

        return CoverageMetrics(
            line_coverage=0,
            branch_coverage=0,
            function_coverage=0,
            total_lines=0,
            covered_lines=0,
            total_branches=0,
            covered_branches=0
        )

    def _run_mutation_tests(
        self,
        source_file: str,
        mutations: List[Mutation],
        test_suite: TestSuite
    ) -> MutationResult:
        """Run mutation testing."""
        from mutator_agent import MutatorAgent
        mutator = MutatorAgent(self.config)

        test_results = {}

        for mutation in mutations[:10]:  # Limit to 10 mutations for efficiency
            try:
                # Apply mutation
                mutated_code = mutator.apply_mutation(source_file, mutation)

                # Write mutated file
                mutated_file = f"{source_file}.mutant.py"
                with open(mutated_file, "w", encoding="utf-8") as f:
                    f.write(mutated_code)

                # Run tests against mutated code
                test_file = self._create_test_file(test_suite)
                cmd = [
                    "python", "-m", "pytest",
                    test_file,
                    "-q",
                    "--tb=no"
                ]

                proc = subprocess.run(
                    cmd,
                    capture_output=True,
                    text=True,
                    timeout=30
                )

                # If tests fail, mutation was killed
                test_results[mutation.id] = proc.returncode != 0

                # Cleanup
                os.remove(mutated_file)
                os.remove(test_file)

            except Exception as e:
                test_results[mutation.id] = False

        # Generate mutation report
        return mutator.generate_mutation_report(mutations, test_results)

    def _identify_issues(
        self,
        test_results: Dict[str, Any],
        coverage: CoverageMetrics,
        mutation_result: Optional[MutationResult]
    ) -> List[str]:
        """Identify issues with the test suite."""
        issues = []

        # Check test failures
        if test_results.get("failed", 0) > 0:
            issues.append(f"{test_results['failed']} tests failed")

        if test_results.get("errors", 0) > 0:
            issues.append(f"{test_results['errors']} tests had errors")

        # Check coverage
        if coverage.line_coverage < 70:
            issues.append(f"Low line coverage: {coverage.line_coverage:.1f}%")

        if coverage.branch_coverage < 60:
            issues.append(f"Low branch coverage: {coverage.branch_coverage:.1f}%")

        # Check mutation score
        if mutation_result and mutation_result.mutation_score < self.config.mutation.threshold * 100:
            issues.append(
                f"Low mutation score: {mutation_result.mutation_score:.1f}% "
                f"(threshold: {self.config.mutation.threshold * 100}%)"
            )

        return issues

    def _generate_recommendations(
        self,
        test_results: Dict[str, Any],
        coverage: CoverageMetrics,
        mutation_result: Optional[MutationResult],
        issues: List[str]
    ) -> List[str]:
        """Generate recommendations for improving tests."""
        recommendations = []

        if coverage.line_coverage < 70:
            recommendations.append(
                "Add more tests to increase line coverage. Focus on uncovered lines."
            )

        if coverage.branch_coverage < 60:
            recommendations.append(
                "Add tests for untested branches. Use parameterized tests for conditionals."
            )

        if mutation_result and mutation_result.mutation_score < 70:
            survived = mutation_result.survived_mutations
            recommendations.append(
                f"{survived} mutations survived. Add tests to kill these mutants."
            )

        if test_results.get("failed", 0) > 0:
            recommendations.append(
                "Fix failing tests before adding new ones."
            )

        if not recommendations:
            recommendations.append("Test suite looks good! Consider adding edge case tests.")

        return recommendations

    def validate_with_ai(
        self,
        test_suite: TestSuite,
        source_file: str,
        validation_result: ValidationResult
    ) -> str:
        """Use AI to provide detailed analysis of validation results."""
        prompt = f"""Analyze the following test validation results:

Test Suite: {test_suite.module_name}
Total Tests: {validation_result.total_tests}
Passed: {validation_result.tests_passed}
Failed: {validation_result.tests_failed}
Errors: {validation_result.tests_errors}

Coverage:
- Line: {validation_result.coverage.line_coverage:.1f}%
- Branch: {validation_result.coverage.branch_coverage:.1f}%

Mutation Score: {validation_result.mutation_result.mutation_score if validation_result.mutation_result else 'N/A'}%

Issues found: {validation_result.issues}

Provide:
1. Summary of test quality
2. Specific areas needing improvement
3. Priority actions for better coverage
4. Suggestions for mutation test improvements"""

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
                max_tokens=1000
            )
            return response.choices[0].message.content
        except Exception as e:
            return f"AI analysis failed: {str(e)}"
