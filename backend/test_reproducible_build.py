#!/usr/bin/env python3
"""
Test Script for Reproducible Builds with Identical Dependency Versions

This script demonstrates and validates that builds are reproducible
with identical dependency versions across different environments.
"""

import os
import sys
import subprocess
import tempfile
import importlib.metadata
from pathlib import Path


def get_dependency_versions():
    """Get the current versions of all installed dependencies."""
    # Get list of installed packages
    result = subprocess.run([sys.executable, '-m', 'pip', 'list', '--format', 'freeze'],
                           capture_output=True, text=True)

    if result.returncode != 0:
        print(f"[ERROR] Failed to get package list: {result.stderr}")
        return None

    packages = {}
    for line in result.stdout.strip().split('\n'):
        if line and '==' in line:
            package, version = line.split('==', 1)
            packages[package.lower()] = version

    return packages


def create_fresh_environment_and_install(requirements_path):
    """Create a fresh virtual environment and install dependencies."""
    with tempfile.TemporaryDirectory() as temp_dir:
        venv_path = Path(temp_dir) / "test_venv"

        # Create virtual environment
        print(f"[INFO] Creating virtual environment at {venv_path}")
        if sys.platform.startswith('win'):
            venv_cmd = [sys.executable, '-m', 'venv', str(venv_path)]
        else:
            venv_cmd = [sys.executable, '-m', 'venv', str(venv_path)]

        result = subprocess.run(venv_cmd, capture_output=True, text=True)
        if result.returncode != 0:
            print(f"[ERROR] Failed to create virtual environment: {result.stderr}")
            return None

        # Determine activation script path
        if sys.platform.startswith('win'):
            pip_path = venv_path / 'Scripts' / 'pip.exe'
        else:
            pip_path = venv_path / 'bin' / 'pip'

        # Install dependencies using uv
        print(f"[INFO] Installing dependencies from {requirements_path}")
        install_cmd = ['uv', 'pip', 'install', '-r', requirements_path]

        # Run in the virtual environment context
        env = os.environ.copy()
        env['VIRTUAL_ENV'] = str(venv_path)
        env['PATH'] = str(venv_path / 'Scripts' if sys.platform.startswith('win') else venv_path / 'bin') + os.pathsep + env.get('PATH', '')

        result = subprocess.run(install_cmd, capture_output=True, text=True, env=env)
        if result.returncode != 0:
            print(f"[ERROR] Failed to install dependencies: {result.stderr}")
            return None

        # Get dependency versions in the fresh environment
        print("[INFO] Getting dependency versions in fresh environment")
        result = subprocess.run([str(pip_path), 'list', '--format', 'freeze'],
                               capture_output=True, text=True, env=env)

        if result.returncode != 0:
            print(f"[ERROR] Failed to get package list from fresh environment: {result.stderr}")
            return None

        fresh_packages = {}
        for line in result.stdout.strip().split('\n'):
            if line and '==' in line:
                package, version = line.split('==', 1)
                fresh_packages[package.lower()] = version

        return fresh_packages


def compare_dependency_versions(original_versions, fresh_versions):
    """Compare dependency versions between original and fresh environment."""
    if not original_versions or not fresh_versions:
        return False, "One or both version lists are empty"

    differences = []

    # Check for packages in original but not in fresh
    for pkg in original_versions:
        if pkg not in fresh_versions:
            differences.append(f"Missing in fresh: {pkg}=={original_versions[pkg]}")

    # Check for packages in fresh but not in original
    for pkg in fresh_versions:
        if pkg not in original_versions:
            differences.append(f"Extra in fresh: {pkg}=={fresh_versions[pkg]}")

    # Check for version differences
    for pkg in original_versions:
        if pkg in fresh_versions and original_versions[pkg] != fresh_versions[pkg]:
            differences.append(f"Version mismatch for {pkg}: original={original_versions[pkg]}, fresh={fresh_versions[pkg]}")

    return len(differences) == 0, differences


def main():
    """Main function to test reproducible builds."""
    print("Testing reproducible builds with identical dependency versions...")
    print("=" * 60)

    # Get current dependency versions
    print("[STEP 1] Getting current dependency versions...")
    current_versions = get_dependency_versions()
    if not current_versions:
        print("[ERROR] Could not get current dependency versions")
        return 1

    print(f"[OK] Found {len(current_versions)} packages in current environment")

    # Create fresh environment and install dependencies
    print("\n[STEP 2] Creating fresh environment and installing dependencies...")
    requirements_path = "requirements.txt"
    if not Path(requirements_path).exists():
        print(f"[ERROR] Requirements file {requirements_path} not found")
        return 1

    fresh_versions = create_fresh_environment_and_install(requirements_path)
    if not fresh_versions:
        print("[ERROR] Could not get dependency versions from fresh environment")
        return 1

    print(f"[OK] Found {len(fresh_versions)} packages in fresh environment")

    # Compare versions
    print("\n[STEP 3] Comparing dependency versions...")
    is_identical, differences = compare_dependency_versions(current_versions, fresh_versions)

    print("\n" + "=" * 60)
    print("REPRODUCIBLE BUILD VALIDATION RESULTS")
    print("=" * 60)

    if is_identical:
        print("[SUCCESS] All dependency versions are identical!")
        print("[SUCCESS] Builds are reproducible with identical dependency versions.")
        return 0
    else:
        print(f"[FAILURE] Found {len(differences)} differences:")
        for diff in differences[:10]:  # Show first 10 differences
            print(f"  - {diff}")
        if len(differences) > 10:
            print(f"  ... and {len(differences) - 10} more differences")

        print("[FAILURE] Builds are NOT reproducible - dependency versions differ.")
        return 1


if __name__ == "__main__":
    sys.exit(main())