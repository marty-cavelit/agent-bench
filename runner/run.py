#!/usr/bin/env python3
"""Agent Bench — Task Runner

Usage:
    python run.py <task.yaml>           Run a single task
    python run.py <tasks_dir/>          Run all tasks in directory (recursive)
    python run.py <task.yaml> --dry-run Show task prompt without running validation
"""

import argparse
import json
import os
import re
import subprocess
import sys
import tempfile
import time
from pathlib import Path

import yaml

try:
    from rich.console import Console
    from rich.panel import Panel
    from rich.table import Table
    console = Console()
    def print_header(text):
        console.print(Panel(text, style="bold cyan"))
    def print_pass(text):
        console.print(f"  [bold green]✓ PASS[/] {text}")
    def print_fail(text):
        console.print(f"  [bold red]✗ FAIL[/] {text}")
    def print_info(text):
        console.print(f"  [dim]{text}[/]")
except ImportError:
    def print_header(text):
        print(f"\n{'='*60}\n{text}\n{'='*60}")
    def print_pass(text):
        print(f"  ✓ PASS: {text}")
    def print_fail(text):
        print(f"  ✗ FAIL: {text}")
    def print_info(text):
        print(f"  {text}")


def load_task(path: str) -> dict:
    with open(path) as f:
        return yaml.safe_load(f)


def setup_task(task: dict, work_dir: str):
    """Create setup files in the working directory."""
    setup = task.get("setup", {})
    for file_def in setup.get("files", []):
        file_path = os.path.join(work_dir, file_def["path"])
        os.makedirs(os.path.dirname(file_path), exist_ok=True)
        with open(file_path, "w") as f:
            f.write(file_def["content"])
    for cmd in setup.get("commands", []):
        subprocess.run(cmd, shell=True, cwd=work_dir, capture_output=True)


def validate_check(check: dict, work_dir: str) -> tuple[bool, str]:
    """Run a single validation check. Returns (passed, message)."""
    check_type = check["type"]
    env = {**os.environ, "TASK_DIR": work_dir}

    if check_type == "file_exists":
        path = os.path.join(work_dir, check["path"])
        if os.path.exists(path):
            return True, f"File exists: {check['path']}"
        return False, f"File not found: {check['path']}"

    elif check_type == "content_matches":
        path = os.path.join(work_dir, check["path"])
        if not os.path.exists(path):
            return False, f"File not found: {check['path']}"
        content = open(path).read()
        if re.search(check["pattern"], content):
            return True, f"Pattern matched in {check['path']}"
        return False, f"Pattern not found in {check['path']}: {check['pattern']}"

    elif check_type == "content_equals":
        path = os.path.join(work_dir, check["path"])
        if not os.path.exists(path):
            return False, f"File not found: {check['path']}"
        content = open(path).read()
        if content.strip() == check["content"].strip():
            return True, f"Content matches: {check['path']}"
        return False, f"Content mismatch in {check['path']}"

    elif check_type == "command_succeeds":
        result = subprocess.run(
            check["command"], shell=True, cwd=work_dir,
            capture_output=True, text=True, env=env, timeout=30
        )
        if result.returncode == 0:
            return True, f"Command succeeded: {check['command'][:60]}..."
        return False, f"Command failed (exit {result.returncode}): {result.stderr[:200]}"

    elif check_type == "command_output_matches":
        result = subprocess.run(
            check["command"], shell=True, cwd=work_dir,
            capture_output=True, text=True, env=env, timeout=30
        )
        output = result.stdout + result.stderr
        if re.search(check["pattern"], output):
            return True, f"Command output matched: {check['command'][:60]}..."
        return False, f"Command output didn't match pattern: {check['pattern']}"

    elif check_type == "json_field_equals":
        path = os.path.join(work_dir, check["path"])
        if not os.path.exists(path):
            return False, f"File not found: {check['path']}"
        try:
            data = json.load(open(path))
            keys = check["field"].split(".")
            value = data
            for key in keys:
                value = value[key]
            if value == check["value"]:
                return True, f"JSON field {check['field']} == {check['value']}"
            return False, f"JSON field {check['field']}: expected {check['value']}, got {value}"
        except Exception as e:
            return False, f"JSON check failed: {e}"

    return False, f"Unknown check type: {check_type}"


def run_task(task_path: str, dry_run: bool = False) -> dict:
    """Run a single task and return results."""
    task = load_task(task_path)

    print_header(f"{'📋 ' if dry_run else '🏃 '}{task['name']} [{task['difficulty']}]")
    print_info(task["description"])
    print_info(f"Category: {task['category']} | Time limit: {task['time_limit_seconds']}s")
    print_info(f"Tags: {', '.join(task.get('tags', []))}")
    print()
    print(task["prompt"])

    if dry_run:
        return {"id": task["id"], "status": "dry_run"}

    # Setup working directory
    work_dir = tempfile.mkdtemp(prefix=f"agent-bench-{task['id']}-")
    setup_task(task, work_dir)

    print_info(f"Working directory: {work_dir}")
    print_info("Waiting for agent to complete the task...")
    print_info("Press Enter when done (or Ctrl+C to skip)...")

    start_time = time.time()
    try:
        input()
    except KeyboardInterrupt:
        print()
        return {"id": task["id"], "status": "skipped"}

    elapsed = time.time() - start_time
    timed_out = elapsed > task["time_limit_seconds"]

    # Run validation
    results = []
    for check in task.get("validation", []):
        try:
            passed, message = validate_check(check, work_dir)
        except subprocess.TimeoutExpired:
            passed, message = False, f"Validation timed out: {check.get('command', '')[:60]}"
        except Exception as e:
            passed, message = False, f"Validation error: {e}"

        results.append({"passed": passed, "message": message})
        if passed:
            print_pass(message)
        else:
            print_fail(message)

    passed_count = sum(1 for r in results if r["passed"])
    total_count = len(results)
    all_passed = passed_count == total_count

    print()
    status = "pass" if all_passed and not timed_out else "fail"
    if timed_out:
        print_fail(f"Time limit exceeded: {elapsed:.1f}s > {task['time_limit_seconds']}s")

    print_info(f"Result: {passed_count}/{total_count} checks passed in {elapsed:.1f}s")

    return {
        "id": task["id"],
        "name": task["name"],
        "category": task["category"],
        "difficulty": task["difficulty"],
        "status": status,
        "checks_passed": passed_count,
        "checks_total": total_count,
        "elapsed_seconds": round(elapsed, 1),
        "timed_out": timed_out,
    }


def find_tasks(path: str) -> list[str]:
    """Find all .yaml task files under a path."""
    p = Path(path)
    if p.is_file():
        return [str(p)]
    return sorted(str(f) for f in p.rglob("*.yaml"))


def main():
    parser = argparse.ArgumentParser(description="Agent Bench Task Runner")
    parser.add_argument("path", help="Task YAML file or directory")
    parser.add_argument("--dry-run", action="store_true", help="Show prompt only")
    parser.add_argument("--output", "-o", help="Save results JSON to file")
    args = parser.parse_args()

    tasks = find_tasks(args.path)
    if not tasks:
        print(f"No task files found at: {args.path}", file=sys.stderr)
        sys.exit(1)

    print_info(f"Found {len(tasks)} task(s)")
    all_results = []

    for task_path in tasks:
        result = run_task(task_path, dry_run=args.dry_run)
        all_results.append(result)

    # Summary
    if len(all_results) > 1 and not args.dry_run:
        print()
        print_header("Summary")
        for r in all_results:
            icon = "✓" if r["status"] == "pass" else "✗"
            print(f"  {icon} {r['name']}: {r['status']} ({r['checks_passed']}/{r['checks_total']})")

        passed = sum(1 for r in all_results if r["status"] == "pass")
        print(f"\n  Total: {passed}/{len(all_results)} tasks passed")

    # Save results
    if args.output:
        with open(args.output, "w") as f:
            json.dump(all_results, f, indent=2)
        print_info(f"Results saved to {args.output}")


if __name__ == "__main__":
    main()
