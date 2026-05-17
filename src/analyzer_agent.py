"""
Analyzer Agent - Code Analysis & Testable Unit Detection

Parses source code, extracts function signatures, identifies testable units,
and analyzes dependencies for the TestForge pipeline.
"""

import ast
import os
from dataclasses import dataclass, field
from typing import List, Dict, Any, Optional
from openai import OpenAI
from config import get_config, TestForgeConfig


@dataclass
class FunctionInfo:
    """Information about a function extracted from source code."""
    name: str
    args: List[str]
    return_type: Optional[str]
    docstring: Optional[str]
    line_number: int
    complexity: int
    has_side_effects: bool
    dependencies: List[str]


@dataclass
class ClassInfo:
    """Information about a class extracted from source code."""
    name: str
    methods: List[FunctionInfo]
    base_classes: List[str]
    line_number: int


@dataclass
class AnalysisResult:
    """Result of code analysis."""
    file_path: str
    functions: List[FunctionInfo]
    classes: List[ClassInfo]
    imports: List[str]
    testable_units: List[Dict[str, Any]]
    dependency_graph: Dict[str, List[str]]
    summary: str


class AnalyzerAgent:
    """
    Analyzer Agent - Parses source code and identifies testable units.

    This agent performs:
    - Source code parsing using Python AST
    - Function signature extraction
    - Class and method identification
    - Dependency analysis
    - Testable unit identification
    """

    def __init__(self, config: Optional[TestForgeConfig] = None):
        self.config = config or get_config()
        self.client = OpenAI(
            base_url=self.config.mimo.base_url,
            api_key=self.config.mimo.api_key
        )

    def analyze_file(self, file_path: str) -> AnalysisResult:
        """
        Analyze a Python source file and extract testable units.

        Args:
            file_path: Path to the Python source file

        Returns:
            AnalysisResult with extracted information
        """
        with open(file_path, "r", encoding="utf-8") as f:
            source_code = f.read()

        # Parse AST
        tree = ast.parse(source_code)

        # Extract information
        functions = self._extract_functions(tree)
        classes = self._extract_classes(tree)
        imports = self._extract_imports(tree)
        dependency_graph = self._build_dependency_graph(functions, classes, imports)

        # Identify testable units
        testable_units = self._identify_testable_units(functions, classes)

        # Generate summary using AI
        summary = self._generate_summary(
            source_code, functions, classes, imports, testable_units
        )

        return AnalysisResult(
            file_path=file_path,
            functions=functions,
            classes=classes,
            imports=imports,
            testable_units=testable_units,
            dependency_graph=dependency_graph,
            summary=summary
        )

    def _extract_functions(self, tree: ast.AST) -> List[FunctionInfo]:
        """Extract all functions from AST."""
        functions = []

        for node in ast.walk(tree):
            if isinstance(node, ast.FunctionDef) or isinstance(node, ast.AsyncFunctionDef):
                func_info = FunctionInfo(
                    name=node.name,
                    args=[arg.arg for arg in node.args.args],
                    return_type=self._get_return_type(node),
                    docstring=ast.get_docstring(node),
                    line_number=node.lineno,
                    complexity=self._calculate_complexity(node),
                    has_side_effects=self._detect_side_effects(node),
                    dependencies=self._extract_dependencies(node)
                )
                functions.append(func_info)

        return functions

    def _extract_classes(self, tree: ast.AST) -> List[ClassInfo]:
        """Extract all classes from AST."""
        classes = []

        for node in ast.walk(tree):
            if isinstance(node, ast.ClassDef):
                methods = []
                for item in node.body:
                    if isinstance(item, (ast.FunctionDef, ast.AsyncFunctionDef)):
                        method_info = FunctionInfo(
                            name=item.name,
                            args=[arg.arg for arg in item.args.args],
                            return_type=self._get_return_type(item),
                            docstring=ast.get_docstring(item),
                            line_number=item.lineno,
                            complexity=self._calculate_complexity(item),
                            has_side_effects=self._detect_side_effects(item),
                            dependencies=self._extract_dependencies(item)
                        )
                        methods.append(method_info)

                class_info = ClassInfo(
                    name=node.name,
                    methods=methods,
                    base_classes=[base.id if isinstance(base, ast.Name)
                                  else ast.dump(base) for base in node.bases],
                    line_number=node.lineno
                )
                classes.append(class_info)

        return classes

    def _extract_imports(self, tree: ast.AST) -> List[str]:
        """Extract all imports from AST."""
        imports = []

        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                for alias in node.names:
                    imports.append(alias.name)
            elif isinstance(node, ast.ImportFrom):
                module = node.module or ""
                for alias in node.names:
                    imports.append(f"{module}.{alias.name}")

        return imports

    def _get_return_type(self, node: ast.FunctionDef) -> Optional[str]:
        """Extract return type annotation."""
        if node.returns:
            return ast.dump(node.returns)
        return None

    def _calculate_complexity(self, node: ast.FunctionDef) -> int:
        """Calculate cyclomatic complexity."""
        complexity = 1
        for child in ast.walk(node):
            if isinstance(child, (ast.If, ast.While, ast.For, ast.ExceptHandler)):
                complexity += 1
            elif isinstance(child, ast.BoolOp):
                complexity += len(child.values) - 1
        return complexity

    def _detect_side_effects(self, node: ast.FunctionDef) -> bool:
        """Detect if function has side effects (file I/O, network, etc.)."""
        side_effect_indicators = [
            "open", "write", "read", "print",
            "requests", "urllib", "socket",
            "os.remove", "os.rename", "shutil"
        ]
        source = ast.dump(node)
        return any(indicator in source for indicator in side_effect_indicators)

    def _extract_dependencies(self, node: ast.FunctionDef) -> List[str]:
        """Extract function dependencies (called functions)."""
        deps = []
        for child in ast.walk(node):
            if isinstance(child, ast.Call):
                if isinstance(child.func, ast.Name):
                    deps.append(child.func.id)
                elif isinstance(child.func, ast.Attribute):
                    deps.append(child.func.attr)
        return deps

    def _build_dependency_graph(
        self,
        functions: List[FunctionInfo],
        classes: List[ClassInfo],
        imports: List[str]
    ) -> Dict[str, List[str]]:
        """Build a dependency graph."""
        graph = {}

        for func in functions:
            graph[func.name] = func.dependencies

        for cls in classes:
            for method in cls.methods:
                graph[f"{cls.name}.{method.name}"] = method.dependencies

        return graph

    def _identify_testable_units(
        self,
        functions: List[FunctionInfo],
        classes: List[ClassInfo]
    ) -> List[Dict[str, Any]]:
        """Identify units that should be tested."""
        testable = []

        # All public functions are testable
        for func in functions:
            if not func.name.startswith("_"):
                testable.append({
                    "type": "function",
                    "name": func.name,
                    "args": func.args,
                    "priority": "high" if func.complexity > 3 else "medium",
                    "reason": "public function"
                })

        # All public methods are testable
        for cls in classes:
            for method in cls.methods:
                if not method.name.startswith("_"):
                    testable.append({
                        "type": "method",
                        "class": cls.name,
                        "name": method.name,
                        "args": method.args,
                        "priority": "high" if method.complexity > 3 else "medium",
                        "reason": "public method"
                    })

        return testable

    def _generate_summary(
        self,
        source_code: str,
        functions: List[FunctionInfo],
        classes: List[ClassInfo],
        imports: List[str],
        testable_units: List[Dict[str, Any]]
    ) -> str:
        """Generate an AI summary of the code analysis."""
        prompt = f"""Analyze the following code and provide a brief summary:

Source code:
```python
{source_code[:2000]}
```

Extracted information:
- Functions: {[f.name for f in functions]}
- Classes: {[c.name for c in classes]}
- Imports: {imports[:10]}
- Testable units: {len(testable_units)}

Provide a concise summary of:
1. What this code does
2. Key components to test
3. Potential testing challenges
4. Recommended test strategy"""

        try:
            response = self.client.chat.completions.create(
                model=self.config.mimo.model,
                messages=[
                    {"role": "system", "content": "You are a code analysis expert. Provide concise analysis."},
                    {"role": "user", "content": prompt}
                ],
                temperature=self.config.mimo.temperature,
                max_tokens=500
            )
            return response.choices[0].message.content
        except Exception as e:
            return f"Summary generation failed: {str(e)}"

    def analyze_directory(self, directory: str) -> List[AnalysisResult]:
        """Analyze all Python files in a directory."""
        results = []
        for root, dirs, files in os.walk(directory):
            for file in files:
                if file.endswith(".py"):
                    file_path = os.path.join(root, file)
                    try:
                        result = self.analyze_file(file_path)
                        results.append(result)
                    except Exception as e:
                        print(f"Error analyzing {file_path}: {e}")
        return results
