"""
Generator Agent - Test Case Generation

Generates comprehensive test cases including unit tests, integration tests,
edge cases, boundary values, and property-based tests.
"""

from dataclasses import dataclass, field
from typing import List, Dict, Any, Optional
from openai import OpenAI
from config import get_config, TestForgeConfig
from analyzer_agent import AnalysisResult, FunctionInfo


@dataclass
class TestCase:
    """A generated test case."""
    name: str
    test_type: str  # unit, integration, edge, boundary, property
    function_name: str
    test_code: str
    description: str
    priority: int  # 1-5, 5 being highest
    coverage_target: str  # line, branch, function


@dataclass
class TestSuite:
    """A complete test suite for a module."""
    module_name: str
    test_cases: List[TestCase]
    setup_code: str
    imports: List[str]
    total_tests: int
    estimated_coverage: str


class GeneratorAgent:
    """
    Generator Agent - Generates comprehensive test cases.

    This agent generates:
    - Unit tests for individual functions
    - Integration tests for function interactions
    - Edge case tests for boundary conditions
    - Boundary value tests
    - Property-based tests
    """

    def __init__(self, config: Optional[TestForgeConfig] = None):
        self.config = config or get_config()
        self.client = OpenAI(
            base_url=self.config.mimo.base_url,
            api_key=self.config.mimo.api_key
        )

    def generate_tests(self, analysis: AnalysisResult) -> TestSuite:
        """
        Generate a complete test suite based on code analysis.

        Args:
            analysis: Result from AnalyzerAgent

        Returns:
            TestSuite with all generated tests
        """
        test_cases = []

        # Generate unit tests for each function
        for func in analysis.functions:
            if not func.name.startswith("_"):
                unit_tests = self._generate_unit_tests(func, analysis)
                test_cases.extend(unit_tests)

        # Generate unit tests for class methods
        for cls in analysis.classes:
            for method in cls.methods:
                if not method.name.startswith("_"):
                    unit_tests = self._generate_method_tests(cls, method, analysis)
                    test_cases.extend(unit_tests)

        # Generate edge case tests
        edge_tests = self._generate_edge_cases(analysis)
        test_cases.extend(edge_tests)

        # Generate boundary value tests
        boundary_tests = self._generate_boundary_tests(analysis)
        test_cases.extend(boundary_tests)

        # Generate property-based tests
        property_tests = self._generate_property_tests(analysis)
        test_cases.extend(property_tests)

        # Generate integration tests
        integration_tests = self._generate_integration_tests(analysis)
        test_cases.extend(integration_tests)

        # Build test suite
        imports = self._generate_imports(analysis)
        setup_code = self._generate_setup(analysis)

        return TestSuite(
            module_name=analysis.file_path,
            test_cases=test_cases,
            setup_code=setup_code,
            imports=imports,
            total_tests=len(test_cases),
            estimated_coverage=f"{min(90, len(test_cases) * 5)}%"
        )

    def _generate_unit_tests(
        self,
        func: FunctionInfo,
        analysis: AnalysisResult
    ) -> List[TestCase]:
        """Generate unit tests for a function."""
        prompt = f"""Generate comprehensive unit tests for the following function:

Function: {func.name}
Arguments: {func.args}
Docstring: {func.docstring or 'No docstring'}
Complexity: {func.complexity}

Generate tests covering:
1. Normal cases with valid inputs
2. Empty/None inputs
3. Invalid input types
4. Return value validation

Return ONLY the test code in Python pytest format."""

        response = self._call_ai(prompt)

        test_cases = []
        test_cases.append(TestCase(
            name=f"test_{func.name}_normal",
            test_type="unit",
            function_name=func.name,
            test_code=response,
            description=f"Normal case tests for {func.name}",
            priority=4,
            coverage_target="line"
        ))

        return test_cases

    def _generate_method_tests(
        self,
        cls: Any,
        method: FunctionInfo,
        analysis: AnalysisResult
    ) -> List[TestCase]:
        """Generate unit tests for a class method."""
        prompt = f"""Generate unit tests for the following class method:

Class: {cls.name}
Method: {method.name}
Arguments: {method.args}

Generate tests that:
1. Create proper class instances
2. Test method with various inputs
3. Verify state changes

Return ONLY the test code in Python pytest format."""

        response = self._call_ai(prompt)

        return [TestCase(
            name=f"test_{cls.name}_{method.name}",
            test_type="unit",
            function_name=f"{cls.name}.{method.name}",
            test_code=response,
            description=f"Unit tests for {cls.name}.{method.name}",
            priority=4,
            coverage_target="line"
        )]

    def _generate_edge_cases(self, analysis: AnalysisResult) -> List[TestCase]:
        """Generate edge case tests."""
        prompt = f"""Generate edge case tests for the following code:

Functions: {[f.name for f in analysis.functions]}
Classes: {[c.name for c in analysis.classes]}

Generate tests for edge cases:
1. Empty collections
2. Single element collections
3. Very large inputs
4. Special characters in strings
5. Zero and negative numbers

Return ONLY the test code in Python pytest format."""

        response = self._call_ai(prompt)

        return [TestCase(
            name="test_edge_cases",
            test_type="edge",
            function_name="all",
            test_code=response,
            description="Edge case tests for all functions",
            priority=3,
            coverage_target="branch"
        )]

    def _generate_boundary_tests(self, analysis: AnalysisResult) -> List[TestCase]:
        """Generate boundary value tests."""
        prompt = f"""Generate boundary value tests for the following code:

Functions: {[f.name for f in analysis.functions]}

Focus on boundary conditions:
1. Minimum and maximum values
2. Off-by-one errors
3. Integer overflow/underflow
4. Float precision boundaries

Return ONLY the test code in Python pytest format."""

        response = self._call_ai(prompt)

        return [TestCase(
            name="test_boundary_values",
            test_type="boundary",
            function_name="all",
            test_code=response,
            description="Boundary value tests",
            priority=3,
            coverage_target="branch"
        )]

    def _generate_property_tests(self, analysis: AnalysisResult) -> List[TestCase]:
        """Generate property-based tests."""
        prompt = f"""Generate property-based tests for the following code:

Functions: {[f.name for f in analysis.functions]}

Generate property-based tests using hypothesis:
1. Test invariants that should always hold
2. Test commutativity where applicable
3. Test idempotency where applicable
4. Test algebraic properties

Return ONLY the test code in Python pytest format with hypothesis."""

        response = self._call_ai(prompt)

        return [TestCase(
            name="test_properties",
            test_type="property",
            function_name="all",
            test_code=response,
            description="Property-based tests using hypothesis",
            priority=2,
            coverage_target="function"
        )]

    def _generate_integration_tests(self, analysis: AnalysisResult) -> List[TestCase]:
        """Generate integration tests."""
        # Find functions that depend on each other
        integration_pairs = []
        for func in analysis.functions:
            for dep in func.dependencies:
                for other_func in analysis.functions:
                    if other_func.name == dep:
                        integration_pairs.append((func.name, dep))

        if not integration_pairs:
            return []

        prompt = f"""Generate integration tests for the following function interactions:

Integration pairs: {integration_pairs[:5]}

Generate tests that:
1. Test function A calling function B
2. Verify data flow between functions
3. Test error propagation

Return ONLY the test code in Python pytest format."""

        response = self._call_ai(prompt)

        return [TestCase(
            name="test_integration",
            test_type="integration",
            function_name="multiple",
            test_code=response,
            description="Integration tests for function interactions",
            priority=3,
            coverage_target="function"
        )]

    def _generate_imports(self, analysis: AnalysisResult) -> List[str]:
        """Generate necessary imports for tests."""
        imports = ["import pytest"]
        if any(func.args for func in analysis.functions):
            imports.append("from typing import Any, List, Dict")
        return imports

    def _generate_setup(self, analysis: AnalysisResult) -> str:
        """Generate test setup code."""
        setup = "@pytest.fixture\ndef setup():\n    \"\"\"Test setup.\"\"\"\n    pass"
        return setup

    def _call_ai(self, prompt: str) -> str:
        """Call the Mimo API for test generation."""
        try:
            response = self.client.chat.completions.create(
                model=self.config.mimo.model,
                messages=[
                    {
                        "role": "system",
                        "content": "You are a Python testing expert. Generate clean, "
                                   "comprehensive pytest test code. Only return the test code."
                    },
                    {"role": "user", "content": prompt}
                ],
                temperature=self.config.mimo.temperature,
                max_tokens=self.config.mimo.max_tokens
            )
            return response.choices[0].message.content
        except Exception as e:
            return f"# Test generation failed: {str(e)}\npass"
