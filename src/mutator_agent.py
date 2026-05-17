"""
Mutator Agent - Mutation Testing

Creates mutation variants of source code to evaluate test quality.
Applies boundary mutations, operator mutations, and statement deletions.
"""

import ast
import copy
import random
from dataclasses import dataclass, field
from typing import List, Dict, Any, Optional
from openai import OpenAI
from config import get_config, TestForgeConfig
from analyzer_agent import AnalysisResult


@dataclass
class Mutation:
    """A single mutation applied to source code."""
    id: str
    operator: str  # boundary, operator, statement_deletion
    original_line: str
    mutated_line: str
    line_number: int
    description: str


@dataclass
class MutationResult:
    """Result of mutation testing."""
    source_file: str
    mutations: List[Mutation]
    total_mutations: int
    killed_mutations: int
    survived_mutations: int
    mutation_score: float
    mutation_details: List[Dict[str, Any]]


class MutatorAgent:
    """
    Mutator Agent - Creates mutation variants for mutation testing.

    This agent applies various mutation operators:
    - Boundary mutations: changing boundary values
    - Operator mutations: changing arithmetic/comparison operators
    - Statement deletions: removing statements
    """

    def __init__(self, config: Optional[TestForgeConfig] = None):
        self.config = config or get_config()
        self.client = OpenAI(
            base_url=self.config.mimo.base_url,
            api_key=self.config.mimo.api_key
        )
        self.operators = self.config.mutation.operators

    def create_mutations(self, analysis: AnalysisResult) -> List[Mutation]:
        """
        Create mutations for the analyzed code.

        Args:
            analysis: Result from AnalyzerAgent

        Returns:
            List of Mutation objects
        """
        mutations = []

        with open(analysis.file_path, "r", encoding="utf-8") as f:
            lines = f.readlines()

        mutation_id = 0

        for i, line in enumerate(lines):
            line_stripped = line.strip()

            # Skip empty lines, imports, and comments
            if not line_stripped or line_stripped.startswith("#") or line_stripped.startswith("import"):
                continue

            # Apply boundary mutations
            if "boundary" in self.operators:
                boundary_mutations = self._apply_boundary_mutations(
                    line_stripped, i + 1, mutation_id
                )
                mutations.extend(boundary_mutations)
                mutation_id += len(boundary_mutations)

            # Apply operator mutations
            if "operator" in self.operators:
                operator_mutations = self._apply_operator_mutations(
                    line_stripped, i + 1, mutation_id
                )
                mutations.extend(operator_mutations)
                mutation_id += len(operator_mutations)

            # Apply statement deletions
            if "statement_deletion" in self.operators:
                deletion = self._apply_statement_deletion(
                    line_stripped, i + 1, mutation_id
                )
                if deletion:
                    mutations.append(deletion)
                    mutation_id += 1

        # Limit mutations
        max_mutations = self.config.mutation.max_mutations
        if len(mutations) > max_mutations:
            mutations = random.sample(mutations, max_mutations)

        return mutations

    def _apply_boundary_mutations(
        self,
        line: str,
        line_number: int,
        start_id: int
    ) -> List[Mutation]:
        """Apply boundary mutations to a line."""
        mutations = []

        # Common boundary value replacements
        boundary_replacements = {
            "0": ["1", "-1"],
            "1": ["0", "2"],
            "-1": ["0", "-2"],
            "True": ["False"],
            "False": ["True"],
            "None": ["0", "''", "[]"],
        }

        for original, replacements in boundary_replacements.items():
            if original in line:
                for replacement in replacements[:1]:  # Limit to 1 replacement per value
                    mutated_line = line.replace(original, replacement, 1)
                    if mutated_line != line:
                        mutations.append(Mutation(
                            id=f"boundary_{start_id}",
                            operator="boundary",
                            original_line=line,
                            mutated_line=mutated_line,
                            line_number=line_number,
                            description=f"Changed boundary value {original} to {replacement}"
                        ))
                        start_id += 1

        return mutations

    def _apply_operator_mutations(
        self,
        line: str,
        line_number: int,
        start_id: int
    ) -> List[Mutation]:
        """Apply operator mutations to a line."""
        mutations = []

        # Operator replacements
        operator_replacements = {
            "+": ["-", "*"],
            "-": ["+", "//"],
            "*": ["+", "**"],
            "/": ["//", "*"],
            "//": ["/", "%"],
            "%": ["//"],
            "==": ["!=", ">=", "<="],
            "!=": ["==", "<", ">"],
            ">": [">=", "<", "<="],
            "<": ["<=", ">", ">="],
            ">=": [">", "==", "<"],
            "<=": ["<", "==", ">"],
            "and": ["or"],
            "or": ["and"],
        }

        for original, replacements in operator_replacements.items():
            # Check if the operator is used as an actual operator
            if f" {original} " in line or line.startswith(f"{original} "):
                replacement = replacements[0]
                mutated_line = line.replace(f" {original} ", f" {replacement} ", 1)
                if mutated_line != line:
                    mutations.append(Mutation(
                        id=f"operator_{start_id}",
                        operator="operator",
                        original_line=line,
                        mutated_line=mutated_line,
                        line_number=line_number,
                        description=f"Changed operator {original} to {replacement}"
                    ))
                    start_id += 1

        return mutations

    def _apply_statement_deletion(
        self,
        line: str,
        line_number: int,
        mutation_id: int
    ) -> Optional[Mutation]:
        """Apply statement deletion mutation."""
        # Only delete non-critical statements
        deletable_keywords = ["return", "print", "log"]
        if any(keyword in line for keyword in deletable_keywords):
            return Mutation(
                id=f"deletion_{mutation_id}",
                operator="statement_deletion",
                original_line=line,
                mutated_line="# DELETED: " + line,
                line_number=line_number,
                description=f"Deleted statement: {line[:50]}..."
            )
        return None

    def apply_mutation(self, file_path: str, mutation: Mutation) -> str:
        """
        Apply a single mutation to a file and return mutated code.

        Args:
            file_path: Path to the source file
            mutation: The mutation to apply

        Returns:
            Mutated source code as string
        """
        with open(file_path, "r", encoding="utf-8") as f:
            lines = f.readlines()

        # Apply the mutation
        mutated_lines = []
        for i, line in enumerate(lines):
            if i + 1 == mutation.line_number:
                if mutation.operator == "statement_deletion":
                    # Comment out the line
                    mutated_lines.append(f"# {line}")
                else:
                    # Replace the line
                    indent = len(line) - len(line.lstrip())
                    mutated_lines.append(" " * indent + mutation.mutated_line + "\n")
            else:
                mutated_lines.append(line)

        return "".join(mutated_lines)

    def generate_mutation_report(
        self,
        mutations: List[Mutation],
        test_results: Dict[str, bool]
    ) -> MutationResult:
        """
        Generate a mutation testing report.

        Args:
            mutations: List of mutations created
            test_results: Dict mapping mutation id to whether it was killed

        Returns:
            MutationResult with statistics
        """
        killed = sum(1 for result in test_results.values() if result)
        survived = sum(1 for result in test_results.values() if not result)
        total = len(test_results)

        mutation_score = (killed / total * 100) if total > 0 else 0

        mutation_details = []
        for mutation in mutations:
            was_killed = test_results.get(mutation.id, False)
            mutation_details.append({
                "id": mutation.id,
                "operator": mutation.operator,
                "line": mutation.line_number,
                "description": mutation.description,
                "killed": was_killed
            })

        return MutationResult(
            source_file="",
            mutations=mutations,
            total_mutations=total,
            killed_mutations=killed,
            survived_mutations=survived,
            mutation_score=mutation_score,
            mutation_details=mutation_details
        )
