"""
TestForge - Main Pipeline Orchestrator

Coordinates the 5-agent pipeline for intelligent test generation
and mutation testing.
"""

import os
import sys
import argparse
from datetime import datetime

from config import get_config, TestForgeConfig
from analyzer_agent import AnalyzerAgent
from generator_agent import GeneratorAgent
from mutator_agent import MutatorAgent
from validator_agent import ValidatorAgent
from reporter_agent import ReporterAgent


class TestForgePipeline:
    """
    TestForge Pipeline - Orchestrates the 5-agent test generation pipeline.

    Pipeline:
    1. Analyzer Agent - Parse source code
    2. Generator Agent - Generate tests
    3. Mutator Agent - Create mutations
    4. Validator Agent - Validate tests
    5. Reporter Agent - Generate reports
    """

    def __init__(self, config: TestForgeConfig = None):
        self.config = config or get_config()
        self.analyzer = AnalyzerAgent(self.config)
        self.generator = GeneratorAgent(self.config)
        self.mutator = MutatorAgent(self.config)
        self.validator = ValidatorAgent(self.config)
        self.reporter = ReporterAgent(self.config)

    def run(self, source_path: str) -> dict:
        """
        Run the complete test generation pipeline.

        Args:
            source_path: Path to source file or directory

        Returns:
            Dictionary with pipeline results
        """
        print("=" * 60)
        print("TestForge - Intelligent Test Generation Pipeline")
        print("=" * 60)
        start_time = datetime.now()

        results = {
            "source_path": source_path,
            "start_time": start_time.isoformat(),
            "stages": {}
        }

        try:
            # Stage 1: Analysis
            print("\n[1/5] Analyzing source code...")
            analysis = self.analyzer.analyze_file(source_path)
            results["stages"]["analysis"] = {
                "functions": len(analysis.functions),
                "classes": len(analysis.classes),
                "testable_units": len(analysis.testable_units),
                "success": True
            }
            print(f"  Found {len(analysis.functions)} functions, {len(analysis.classes)} classes")
            print(f"  Identified {len(analysis.testable_units)} testable units")

            # Stage 2: Test Generation
            print("\n[2/5] Generating test cases...")
            test_suite = self.generator.generate_tests(analysis)
            results["stages"]["generation"] = {
                "total_tests": test_suite.total_tests,
                "estimated_coverage": test_suite.estimated_coverage,
                "success": True
            }
            print(f"  Generated {test_suite.total_tests} test cases")
            print(f"  Estimated coverage: {test_suite.estimated_coverage}")

            # Stage 3: Mutation Creation
            print("\n[3/5] Creating mutations...")
            mutations = self.mutator.create_mutations(analysis)
            results["stages"]["mutation"] = {
                "total_mutations": len(mutations),
                "operators_used": list(set(m.operator for m in mutations)),
                "success": True
            }
            print(f"  Created {len(mutations)} mutations")

            # Stage 4: Validation
            print("\n[4/5] Validating tests...")
            validation = self.validator.validate(test_suite, source_path, mutations)
            results["stages"]["validation"] = {
                "passed": validation.tests_passed,
                "failed": validation.tests_failed,
                "coverage": validation.coverage.line_coverage,
                "mutation_score": validation.mutation_result.mutation_score if validation.mutation_result else None,
                "success": True
            }
            print(f"  Tests passed: {validation.tests_passed}/{validation.total_tests}")
            print(f"  Line coverage: {validation.coverage.line_coverage:.1f}%")
            if validation.mutation_result:
                print(f"  Mutation score: {validation.mutation_result.mutation_score:.1f}%")

            # Stage 5: Report Generation
            print("\n[5/5] Generating report...")
            report = self.reporter.generate_report(
                analysis, test_suite, validation, validation.mutation_result
            )
            results["stages"]["report"] = {
                "title": report.title,
                "issues": len(report.issues),
                "recommendations": len(report.recommendations),
                "success": True
            }
            print(f"  Report generated: {report.title}")

            # Print summary
            end_time = datetime.now()
            duration = (end_time - start_time).total_seconds()

            print("\n" + "=" * 60)
            print("Pipeline Complete!")
            print("=" * 60)
            print(f"Duration: {duration:.1f}s")
            print(f"Issues found: {len(report.issues)}")
            print(f"Recommendations: {len(report.recommendations)}")

            if report.issues:
                print("\nIssues:")
                for issue in report.issues[:5]:
                    print(f"  - {issue}")

            if report.recommendations:
                print("\nRecommendations:")
                for rec in report.recommendations[:3]:
                    print(f"  - {rec}")

            results["success"] = True
            results["duration"] = duration

        except Exception as e:
            print(f"\nError: {str(e)}")
            results["success"] = False
            results["error"] = str(e)

        return results

    def run_interactive(self):
        """Run the pipeline in interactive mode."""
        print("TestForge Interactive Mode")
        print("Enter 'quit' to exit\n")

        while True:
            source_path = input("Enter source file path (or 'quit'): ").strip()

            if source_path.lower() in ['quit', 'exit', 'q']:
                break

            if not os.path.exists(source_path):
                print(f"File not found: {source_path}")
                continue

            results = self.run(source_path)
            print("\n" + "-" * 40 + "\n")


def main():
    """Main entry point."""
    parser = argparse.ArgumentParser(
        description="TestForge - Intelligent Test Generation Pipeline"
    )
    parser.add_argument(
        "--source", "-s",
        help="Path to source file or directory"
    )
    parser.add_argument(
        "--interactive", "-i",
        action="store_true",
        help="Run in interactive mode"
    )
    parser.add_argument(
        "--output", "-o",
        default="./output",
        help="Output directory for reports"
    )
    parser.add_argument(
        "--verbose", "-v",
        action="store_true",
        help="Enable verbose output"
    )

    args = parser.parse_args()

    # Configure
    config = get_config()
    config.pipeline.output_dir = args.output

    # Create pipeline
    pipeline = TestForgePipeline(config)

    # Run
    if args.interactive:
        pipeline.run_interactive()
    elif args.source:
        if not os.path.exists(args.source):
            print(f"Error: Source path not found: {args.source}")
            sys.exit(1)
        results = pipeline.run(args.source)
        sys.exit(0 if results.get("success") else 1)
    else:
        parser.print_help()
        sys.exit(1)


if __name__ == "__main__":
    main()
