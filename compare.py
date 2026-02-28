#!/usr/bin/env python3
"""
Prompt Compare - Run promptfoo evaluation and display results.

Usage:
    uv run compare.py [--eval] [--view] [--no-cache]
"""

import argparse
import shutil
import subprocess
import sys


def check_prerequisites():
    """Check that npx is available."""
    if not shutil.which("npx"):
        print("Error: npx not found. Install Node.js first: https://nodejs.org/")
        sys.exit(1)
    print("[OK] npx found")


def run_eval(no_cache: bool = False):
    """Run promptfoo evaluation."""
    cmd = ["npx", "promptfoo@latest", "eval"]
    if no_cache:
        cmd.append("--no-cache")

    print(f"\n>>> Running: {' '.join(cmd)}")
    print("=" * 60)
    result = subprocess.run(cmd, cwd=".")
    return result.returncode


def run_view():
    """Open promptfoo web UI to view results."""
    cmd = ["npx", "promptfoo@latest", "view"]
    print(f"\n>>> Running: {' '.join(cmd)}")
    print("Open http://localhost:15500 in your browser")
    print("Press Ctrl+C to stop the server")
    print("=" * 60)
    try:
        subprocess.run(cmd, cwd=".")
    except KeyboardInterrupt:
        print("\nServer stopped.")


def main():
    parser = argparse.ArgumentParser(description="Compare raw vs optimized prompts using promptfoo")
    parser.add_argument("--eval", action="store_true", default=True, help="Run evaluation (default)")
    parser.add_argument("--view", action="store_true", help="Open web UI after evaluation")
    parser.add_argument("--no-cache", action="store_true", help="Disable result caching")
    parser.add_argument("--view-only", action="store_true", help="Only open web UI, skip evaluation")
    args = parser.parse_args()

    check_prerequisites()

    if args.view_only:
        run_view()
        return

    exit_code = run_eval(no_cache=args.no_cache)

    if exit_code != 0:
        print(f"\nEvaluation failed with exit code {exit_code}")
        sys.exit(exit_code)

    print("\nEvaluation complete!")

    if args.view:
        run_view()
    else:
        print("Run with --view to open the web UI, or run: npx promptfoo@latest view")


if __name__ == "__main__":
    main()
