"""
Tests for Analyzer Agent
"""

import pytest
import os
import sys

# Add parent directory to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.analyzer_agent import AnalyzerAgent, FunctionInfo, ClassInfo, AnalysisResult


class TestAnalyzerAgent:
    """Test cases for AnalyzerAgent."""

    def test_init(self):
        """Test AnalyzerAgent initialization."""
        agent = AnalyzerAgent()
        assert agent is not None
        assert agent.config is not None

    def test_extract_functions(self):
        """Test function extraction from source code."""
        agent = AnalyzerAgent()

        # Create a simple test file
        test_code = """
def add(a, b):
    return a + b

def subtract(a, b):
    return a - b
"""

        import tempfile
        with tempfile.NamedTemporaryFile(mode='w', suffix='.py', delete=False) as f:
            f.write(test_code)
            temp_path = f.name

        try:
            result = agent.analyze_file(temp_path)
            assert len(result.functions) == 2
            assert result.functions[0].name == "add"
            assert result.functions[1].name == "subtract"
        finally:
            os.unlink(temp_path)

    def test_extract_classes(self):
        """Test class extraction from source code."""
        agent = AnalyzerAgent()

        test_code = """
class Calculator:
    def __init__(self):
        self.result = 0

    def add(self, a, b):
        return a + b
"""

        import tempfile
        with tempfile.NamedTemporaryFile(mode='w', suffix='.py', delete=False) as f:
            f.write(test_code)
            temp_path = f.name

        try:
            result = agent.analyze_file(temp_path)
            assert len(result.classes) == 1
            assert result.classes[0].name == "Calculator"
            assert len(result.classes[0].methods) == 2
        finally:
            os.unlink(temp_path)

    def test_calculate_complexity(self):
        """Test cyclomatic complexity calculation."""
        agent = AnalyzerAgent()

        # Simple function (complexity 1)
        simple_code = "def simple(): return 1"
        import ast
        tree = ast.parse(simple_code)
        func = tree.body[0]
        complexity = agent._calculate_complexity(func)
        assert complexity == 1

    def test_identify_testable_units(self):
        """Test testable unit identification."""
        agent = AnalyzerAgent()

        test_code = """
def public_func():
    pass

def _private_func():
    pass

class MyClass:
    def public_method(self):
        pass

    def _private_method(self):
        pass
"""

        import tempfile
        with tempfile.NamedTemporaryFile(mode='w', suffix='.py', delete=False) as f:
            f.write(test_code)
            temp_path = f.name

        try:
            result = agent.analyze_file(temp_path)
            # Should identify public functions and methods
            assert len(result.testable_units) >= 2
        finally:
            os.unlink(temp_path)


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
