#!/usr/bin/env python3
"""
Deployment Verification Script for Dependency Consistency

This script verifies that all required dependencies are installed and consistent
across different deployment environments for the RAG Chatbot API.
"""

import sys
import subprocess
import importlib
import importlib.metadata
from pathlib import Path


def check_python_version():
    """Check that Python version meets requirements."""
    print("Checking Python version...")
    major, minor = sys.version_info[:2]
    if major < 3 or (major == 3 and minor < 11):
        print(f"[ERROR] Python 3.11+ required, but {major}.{minor} found")
        return False
    print(f"[OK] Python {major}.{minor} meets requirements")
    return True


def check_uv_installed():
    """Check if uv package manager is installed."""
    print("Checking if uv package manager is installed...")
    try:
        result = subprocess.run(['uv', '--version'], capture_output=True, text=True)
        if result.returncode == 0:
            print(f"[OK] uv package manager installed: {result.stdout.strip()}")
            return True
        else:
            print("[ERROR] uv package manager not found")
            return False
    except FileNotFoundError:
        print("[ERROR] uv package manager not found")
        return False


def check_dependencies_from_requirements(requirements_file="requirements.txt"):
    """Verify that all dependencies from requirements.txt can be imported."""
    print(f"Checking dependencies from {requirements_file}...")

    try:
        with open(requirements_file, 'r') as f:
            requirements = f.readlines()

        # Extract package names from requirements
        packages = []
        for req in requirements:
            req = req.strip()
            if req and not req.startswith('#'):
                # Extract package name (before version specifiers)
                pkg_name = req.split('>=')[0].split('==')[0].split('<=')[0].split('~')[0].split('!=')[0].strip()
                packages.append(pkg_name)

        print(f"Found {len(packages)} packages to verify: {', '.join(packages)}")

        # Try to import each package
        failed_imports = []
        for pkg in packages:
            try:
                # Some packages have different import names than package names
                import_name = pkg.replace('-', '_')  # Convert package name to module name

                # Handle special cases where import name differs from package name
                if pkg == 'python-dotenv':
                    import_name = 'dotenv'  # python-dotenv imports as dotenv
                elif pkg == 'beautifulsoup4':
                    import_name = 'bs4'  # beautifulsoup4 imports as bs4

                importlib.import_module(import_name)
                print(f"[OK] {pkg} imported successfully (as '{import_name}')")
            except ImportError as e:
                failed_imports.append((pkg, str(e)))
                print(f"[ERROR] Failed to import {pkg}: {e}")

        if failed_imports:
            print(f"[ERROR] {len(failed_imports)} packages failed to import")
            return False
        else:
            print(f"[OK] All {len(packages)} packages imported successfully")
            return True

    except FileNotFoundError:
        print(f"[ERROR] Requirements file {requirements_file} not found")
        return False


def check_dependency_versions(requirements_file="requirements.txt"):
    """Check that installed versions match requirements."""
    print(f"Checking dependency versions from {requirements_file}...")

    try:
        with open(requirements_file, 'r') as f:
            requirements = f.readlines()

        mismatched = []
        for req in requirements:
            req = req.strip()
            if req and not req.startswith('#'):
                # Extract package name and version constraint
                if '>=' in req:
                    pkg_name, version_constraint = req.split('>=', 1)
                    pkg_name = pkg_name.strip()
                    version_constraint = version_constraint.strip()
                    try:
                        installed_version = importlib.metadata.version(pkg_name)
                        # Simple version check - ensure installed version is >= required
                        installed_parts = [int(x) for x in installed_version.split('.')[:3]]
                        required_parts = [int(x) for x in version_constraint.split('.')[:3]]

                        if installed_parts >= required_parts:
                            print(f"[OK] {req} - installed: {installed_version}")
                        else:
                            mismatched.append(f"{pkg_name}: installed {installed_version} < required {version_constraint}")
                            print(f"[ERROR] {req} - installed: {installed_version}")
                    except importlib.metadata.PackageNotFoundError:
                        mismatched.append(f"{pkg_name} not found")
                        print(f"[ERROR] {pkg_name} not found")
                elif '==' in req:
                    pkg_name, version_constraint = req.split('==', 1)
                    pkg_name = pkg_name.strip()
                    version_constraint = version_constraint.strip()
                    try:
                        installed_version = importlib.metadata.version(pkg_name)
                        if installed_version == version_constraint:
                            print(f"[OK] {req} - installed: {installed_version}")
                        else:
                            mismatched.append(f"{pkg_name}: installed {installed_version} != required {version_constraint}")
                            print(f"[ERROR] {req} - installed: {installed_version}")
                    except importlib.metadata.PackageNotFoundError:
                        mismatched.append(f"{pkg_name} not found")
                        print(f"[ERROR] {pkg_name} not found")
                else:
                    # For packages without version constraints, just check if installed
                    pkg_name = req.split('>=')[0].split('==')[0].split('<=')[0].split('~')[0].split('!=')[0].strip()
                    try:
                        installed_version = importlib.metadata.version(pkg_name)
                        print(f"[OK] {pkg_name} - installed: {installed_version}")
                    except importlib.metadata.PackageNotFoundError:
                        mismatched.append(f"{pkg_name} not found")
                        print(f"[ERROR] {pkg_name} not found")

        if mismatched:
            print(f"[ERROR] {len(mismatched)} version conflicts or missing packages found")
            return False
        else:
            print(f"[OK] All dependencies have correct versions")
            return True

    except FileNotFoundError:
        print(f"[ERROR] Requirements file {requirements_file} not found")
        return False


def main():
    """Main verification function."""
    print("Starting deployment verification for dependency consistency...")
    print("=" * 60)

    checks = [
        ("Python Version Check", check_python_version),
        ("UV Package Manager Check", check_uv_installed),
        ("Dependency Import Check", check_dependencies_from_requirements),
        ("Dependency Version Check", check_dependency_versions),
    ]

    results = []
    for check_name, check_func in checks:
        print(f"\n[CHECK] {check_name}")
        print("-" * 40)
        result = check_func()
        results.append((check_name, result))

    print("\n" + "=" * 60)
    print("VERIFICATION SUMMARY")
    print("=" * 60)

    all_passed = True
    for check_name, result in results:
        status = "[PASS]" if result else "[FAIL]"
        print(f"{status} - {check_name}")
        if not result:
            all_passed = False

    print("\n" + "=" * 60)
    if all_passed:
        print("All checks passed! Deployment environment is consistent.")
        return 0
    else:
        print("Some checks failed! Deployment environment has inconsistencies.")
        return 1


if __name__ == "__main__":
    sys.exit(main())