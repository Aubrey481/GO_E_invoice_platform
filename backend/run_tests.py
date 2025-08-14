#!/usr/bin/env python3
"""
Test Runner Script for E-Invoice Backend

Usage:
    python run_tests.py                    # Run unit tests only
    python run_tests.py --coverage         # Run all tests with coverage (excluding E2E)
    python run_tests.py --unit             # Run only unit tests
    python run_tests.py --unit --coverage  # Run unit tests with coverage
    python run_tests.py --integration     # Run only integration tests
    python run_tests.py --integration --coverage # Run integration tests with coverage
    python run_tests.py --e2e             # Run only E2E tests
    python run_tests.py --all             # Run all tests without coverage (excluding E2E)
    python run_tests.py --file <filename> # Run specific test file
"""

import sys
import subprocess
import argparse
from pathlib import Path


def run_command(cmd):
    """Run a command and return the result"""
    try:
        result = subprocess.run(cmd, shell=True, check=True, capture_output=True, text=True)
        print(result.stdout)
        return True
    except subprocess.CalledProcessError as e:
        print(f"Error running command: {e}")
        if e.stdout:
            print(f"STDOUT: {e.stdout}")
        if e.stderr:
            print(f"STDERR: {e.stderr}")
        return False


def load_e2e_environment():
    """Load E2E environment variables"""
    import os
    from pathlib import Path
    
    e2e_env_file = Path("e2e.env")
    if e2e_env_file.exists():
        print("🌍 Loading E2E environment variables...")
        with open(e2e_env_file, 'r') as f:
            for line in f:
                line = line.strip()
                if line and not line.startswith('#'):
                    if '=' in line:
                        key, value = line.split('=', 1)
                        os.environ[key.strip()] = value.strip()
        print("✅ E2E environment loaded")
    else:
        print("⚠️  E2E environment file not found, using defaults")


def main():
    parser = argparse.ArgumentParser(description='Run E-Invoice Backend Tests')
    parser.add_argument('--coverage', action='store_true', help='Run tests with coverage')
    parser.add_argument('--unit', action='store_true', help='Run only unit tests')
    parser.add_argument('--integration', action='store_true', help='Run only integration tests')
    parser.add_argument('--e2e', action='store_true', help='Run only E2E tests')
    parser.add_argument('--all', action='store_true', help='Run all tests without coverage')
    parser.add_argument('--file', type=str, help='Run specific test file')
    
    args = parser.parse_args()
    
    # Handle combinations properly
    if args.unit and args.coverage:
        print("🧪 Running unit tests with coverage...")
        cmd = "python -m pytest tests/ -v -m 'not integration and not backend_frontend_integration and not e2e' --cov=app --cov-report=term-missing --cov-fail-under=39"
    elif args.integration and args.coverage:
        print("🔗 Running integration tests with coverage...")
        cmd = "python -m pytest tests/ -v -m integration --cov=app --cov-report=term-missing --cov-fail-under=39"
    elif args.coverage:
        print("🧪 Running all tests with coverage (excluding E2E)...")
        cmd = "python -m pytest tests/ -v -m 'not e2e' --cov=app --cov-report=term-missing --cov-fail-under=39"
    elif args.unit:
        print("🧪 Running unit tests only...")
        cmd = "python -m pytest tests/ -v -m 'not integration and not backend_frontend_integration and not e2e'"
    elif args.integration:
        print("🔗 Running integration tests only...")
        cmd = "python -m pytest tests/ -v -m integration"
    elif args.e2e:
        print("🌍 Running E2E tests only...")
        load_e2e_environment()
        cmd = "python -m pytest tests/ -v -m e2e"
    elif args.all:
        print("🧪 Running all tests without coverage (excluding E2E)...")
        cmd = "python -m pytest tests/ -v -m 'not e2e' --ignore=tests/test_email_service.py"
    elif args.file:
        print(f"📁 Running test file: {args.file}")
        cmd = f"python -m pytest tests/{args.file} -v"
    else:
        print("🧪 Running unit tests only (default)...")
        cmd = "python -m pytest tests/ -v -m 'not integration and not backend_frontend_integration and not e2e'"
    
    print(f"Command: {cmd}")
    success = run_command(cmd)
    
    if success:
        print("✅ Tests completed successfully!")
    else:
        print("❌ Tests failed!")
        sys.exit(1)


if __name__ == "__main__":
    main()
