#!/usr/bin/env python3
"""
TestForge Demo Script

Demonstrates the complete TestForge pipeline with a sample calculator module.
"""

import os
import sys

# Add parent directory to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.config import get_config
from src.main import TestForgePipeline


def run_demo():
    """Run the TestForge demo."""
    print("TestForge Demo")
    print("=" * 60)
    print("This demo will analyze a sample calculator module,")
    print("generate tests, run mutation testing, and produce a report.")
    print("=" * 60)

    # Get sample code path
    demo_dir = os.path.dirname(os.path.abspath(__file__))
    sample_code = os.path.join(demo_dir, "sample_code", "calculator.py")

    if not os.path.exists(sample_code):
        print(f"Error: Sample code not found at {sample_code}")
        return

    # Configure
    config = get_config()
    config.pipeline.output_dir = os.path.join(demo_dir, "output")

    # Create and run pipeline
    pipeline = TestForgePipeline(config)

    print(f"\nSource file: {sample_code}")
    print(f"Output directory: {config.pipeline.output_dir}\n")

    results = pipeline.run(sample_code)

    if results.get("success"):
        print("\nDemo completed successfully!")
        print(f"Check the output directory for detailed reports.")
    else:
        print(f"\nDemo failed: {results.get('error', 'Unknown error')}")


def run_quick_demo():
    """Run a quick demo with minimal output."""
    demo_dir = os.path.dirname(os.path.abspath(__file__))
    sample_code = os.path.join(demo_dir, "sample_code", "calculator.py")

    config = get_config()
    config.pipeline.output_dir = os.path.join(demo_dir, "output")

    pipeline = TestForgePipeline(config)
    results = pipeline.run(sample_code)

    return results


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description="TestForge Demo")
    parser.add_argument(
        "--quick", "-q",
        action="store_true",
        help="Run quick demo with minimal output"
    )

    args = parser.parse_args()

    if args.quick:
        run_quick_demo()
    else:
        run_demo()
