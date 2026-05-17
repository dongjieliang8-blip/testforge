"""
Tests for Validator Agent
"""

import pytest
import os
import sys

# Add parent directory to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.validator_agent import ValidatorAgent, CoverageMetrics, ValidationResult


class TestValidatorAgent:
    """Test cases for ValidatorAgent."""

    def test_init(self):
        """Test ValidatorAgent initialization."""
        agent = ValidatorAgent()
        assert agent is not None
        assert agent.config is not None

    def test_coverage_metrics_creation(self):
        """Test CoverageMetrics dataclass creation."""
        metrics = CoverageMetrics(
            line_coverage=85.5,
            branch_coverage=72.3,
            function_coverage=90.0,
            total_lines=100,
            covered_lines=85,
            total_branches=50,
            covered_branches=36
        )

        assert metrics.line_coverage == 85.5
        assert metrics.covered_lines == 85

    def test_validation_result_creation(self):
        """Test ValidationResult dataclass creation."""
        metrics = CoverageMetrics(
            line_coverage=85.0,
            branch_coverage=70.0,
            function_coverage=90.0,
            total_lines=100,
            covered_lines=85,
            total_branches=50,
            covered_branches=35
        )

        result = ValidationResult(
            test_suite_name="test_module",
            tests_passed=95,
            tests_failed=5,
            tests_errors=0,
            total_tests=100,
            execution_time=2.5,
            coverage=metrics,
            mutation_result=None,
            issues=[],
            recommendations=[]
        )

        assert result.tests_passed == 95
        assert result.total_tests == 100


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
