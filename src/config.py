"""
TestForge Configuration Management

Handles API keys, model settings, and pipeline configuration.
"""

import os
from dataclasses import dataclass, field
from typing import Optional
from dotenv import load_dotenv


@dataclass
class MimoConfig:
    """Mimo API configuration."""
    base_url: str = "https://token-plan-cn.xiaomimimo.com/v1"
    api_key: str = ""
    model: str = "mimo"
    temperature: float = 0.3
    max_tokens: int = 4096


@dataclass
class MutationConfig:
    """Mutation testing configuration."""
    operators: list = field(default_factory=lambda: [
        "boundary",
        "operator",
        "statement_deletion"
    ])
    threshold: float = 0.8
    max_mutations: int = 50


@dataclass
class PipelineConfig:
    """Pipeline execution configuration."""
    language: str = "python"
    output_dir: str = "./output"
    log_level: str = "INFO"
    timeout: int = 300
    parallel: bool = False


@dataclass
class TestForgeConfig:
    """Main TestForge configuration."""
    mimo: MimoConfig = field(default_factory=MimoConfig)
    mutation: MutationConfig = field(default_factory=MutationConfig)
    pipeline: PipelineConfig = field(default_factory=PipelineConfig)

    @classmethod
    def from_env(cls) -> "TestForgeConfig":
        """Load configuration from environment variables."""
        load_dotenv()

        mimo = MimoConfig(
            base_url=os.getenv("MIMO_BASE_URL", "https://token-plan-cn.xiaomimimo.com/v1"),
            api_key=os.getenv("MIMO_API_KEY", ""),
            model=os.getenv("MIMO_MODEL", "mimo"),
            temperature=float(os.getenv("MIMO_TEMPERATURE", "0.3")),
            max_tokens=int(os.getenv("MIMO_MAX_TOKENS", "4096"))
        )

        mutation_ops = os.getenv("MUTATION_OPERATOR", "boundary,operator,statement_deletion")
        mutation = MutationConfig(
            operators=[op.strip() for op in mutation_ops.split(",")],
            threshold=float(os.getenv("MUTATION_THRESHOLD", "0.8")),
            max_mutations=int(os.getenv("MUTATION_MAX", "50"))
        )

        pipeline = PipelineConfig(
            language=os.getenv("TESTFORGE_LANGUAGE", "python"),
            output_dir=os.getenv("TESTFORGE_OUTPUT_DIR", "./output"),
            log_level=os.getenv("TESTFORGE_LOG_LEVEL", "INFO"),
            timeout=int(os.getenv("TESTFORGE_TIMEOUT", "300")),
            parallel=os.getenv("TESTFORGE_PARALLEL", "false").lower() == "true"
        )

        return cls(mimo=mimo, mutation=mutation, pipeline=pipeline)


def get_config() -> TestForgeConfig:
    """Get the global TestForge configuration."""
    return TestForgeConfig.from_env()
