"""
Tests for Reporter Agent
"""

import pytest
import os
import sys

# Add parent directory to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.reporter_agent import ReporterAgent, TestReport


class TestReporterAgent:
    """Test cases for ReporterAgent."""

    def test_init(self):
        """Test ReporterAgent initialization."""
        agent = ReporterAgent()
        assert agent is not None
        assert agent.config is not None

    def test_test_report_creation(self):
        """Test TestReport dataclass creation."""
        report = TestReport(
            title="Test Report",
            timestamp="2024-01-01T00:00:00",
            source_file="test.py",
            summary="Test summary",
            analysis_summary="Analysis summary",
            test_generation_stats={"total_tests": 50},
            validation_stats={"passed": 45},
            coverage_report="Coverage report",
            mutation_report="Mutation report",
            issues=["Issue 1"],
            recommendations=["Rec 1"],
            detailed_report="Detailed report",
            markdown_report="# Test Report"
        )

        assert report.title == "Test Report"
        assert len(report.issues) == 1


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
