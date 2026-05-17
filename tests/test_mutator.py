"""
Tests for Mutator Agent
"""

import pytest
import os
import sys

# Add parent directory to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.mutator_agent import MutatorAgent, Mutation, MutationResult


class TestMutatorAgent:
    """Test cases for MutatorAgent."""

    def test_init(self):
        """Test MutatorAgent initialization."""
        agent = MutatorAgent()
        assert agent is not None
        assert agent.config is not None

    def test_mutation_creation(self):
        """Test Mutation dataclass creation."""
        mutation = Mutation(
            id="boundary_1",
            operator="boundary",
            original_line="x = 0",
            mutated_line="x = 1",
            line_number=5,
            description="Changed boundary value 0 to 1"
        )

        assert mutation.id == "boundary_1"
        assert mutation.operator == "boundary"
        assert mutation.line_number == 5

    def test_mutation_result_creation(self):
        """Test MutationResult dataclass creation."""
        result = MutationResult(
            source_file="test.py",
            mutations=[],
            total_mutations=10,
            killed_mutations=8,
            survived_mutations=2,
            mutation_score=80.0,
            mutation_details=[]
        )

        assert result.total_mutations == 10
        assert result.mutation_score == 80.0

    def test_apply_boundary_mutations(self):
        """Test boundary mutation application."""
        agent = MutatorAgent()

        # Test line with boundary value
        mutations = agent._apply_boundary_mutations("x = 0", 1, 0)
        assert len(mutations) > 0
        assert mutations[0].operator == "boundary"

    def test_apply_operator_mutations(self):
        """Test operator mutation application."""
        agent = MutatorAgent()

        # Test line with operator
        mutations = agent._apply_operator_mutations("result = a + b", 1, 0)
        assert len(mutations) > 0
        assert mutations[0].operator == "operator"


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
