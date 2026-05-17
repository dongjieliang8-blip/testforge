"""
Tests for Generator Agent
"""

import pytest
import os
import sys

# Add parent directory to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.generator_agent import GeneratorAgent, TestCase, TestSuite


class TestGeneratorAgent:
    """Test cases for GeneratorAgent."""

    def test_init(self):
        """Test GeneratorAgent initialization."""
        agent = GeneratorAgent()
        assert agent is not None
        assert agent.config is not None

    def test_test_case_creation(self):
        """Test TestCase dataclass creation."""
        test_case = TestCase(
            name="test_add",
            test_type="unit",
            function_name="add",
            test_code="def test_add(): assert 1 + 1 == 2",
            description="Test addition",
            priority=4,
            coverage_target="line"
        )

        assert test_case.name == "test_add"
        assert test_case.test_type == "unit"
        assert test_case.priority == 4

    def test_test_suite_creation(self):
        """Test TestSuite dataclass creation."""
        test_cases = [
            TestCase(
                name="test_1",
                test_type="unit",
                function_name="func1",
                test_code="pass",
                description="Test 1",
                priority=4,
                coverage_target="line"
            )
        ]

        suite = TestSuite(
            module_name="test_module",
            test_cases=test_cases,
            setup_code="@pytest.fixture\ndef setup(): pass",
            imports=["import pytest"],
            total_tests=1,
            estimated_coverage="85%"
        )

        assert suite.total_tests == 1
        assert len(suite.test_cases) == 1


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
