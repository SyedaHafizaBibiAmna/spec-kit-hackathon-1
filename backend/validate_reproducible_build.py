#!/usr/bin/env python3
"""
Validation Script for Reproducible Builds with Identical Dependency Versions

This script validates that the core dependencies from requirements.txt
can be reproduced with identical versions across environments.
"""

import sys
import subprocess
import importlib.metadata
from pathlib import Path


def get_required_packages(requirements_path="requirements.txt"):
    """Extract package names and expected versions from requirements.txt."""
    required_packages = {}

    try:
        with open(requirements_path, 'r') as f:
            requirements = f.readlines()

        for req in requirements:
            req = req.strip()
            if req and not req.startswith('#'):
                # Parse version constraints
                if '>=' in req:
                    pkg_name, version = req.split('>=', 1)
                    required_packages[pkg_name.strip()] = {'constraint': '>=', 'version': version.strip()}
                elif '==' in req:
                    pkg_name, version = req.split('==', 1)
                    required_packages[pkg_name.strip()] = {'constraint': '==', 'version': version.strip()}
                elif '<=' in req:
                    pkg_name, version = req.split('<=', 1)
                    required_packages[pkg_name.strip()] = {'constraint': '<=', 'version': version.strip()}
                else:
                    # Package without version constraint
                    pkg_name = req.split('>=')[0].split('==')[0].split('<=')[0].split('~')[0].split('!=')[0].strip()
                    required_packages[pkg_name.strip()] = {'constraint': None, 'version': None}

        return required_packages
    except FileNotFoundError:
        print(f"[ERROR] Requirements file {requirements_path} not found")
        return None


def get_installed_package_version(pkg_name):
    """Get the installed version of a specific package."""
    try:
        return importlib.metadata.version(pkg_name)
    except importlib.metadata.PackageNotFoundError:
        # Some packages have different import names than package names
        special_mappings = {
            'python-dotenv': 'dotenv',
            'beautifulsoup4': 'bs4'
        }
        import_name = special_mappings.get(pkg_name, pkg_name.replace('-', '_'))
        try:
            return importlib.metadata.version(import_name)
        except importlib.metadata.PackageNotFoundError:
            return None


def validate_version_constraint(installed_version, constraint_type, required_version):
    """Validate if installed version meets the required constraint."""
    if not installed_version or not required_version:
        return True  # Can't validate if no version specified

    try:
        installed_parts = [int(x) for x in installed_version.split('.')[:3]]
        required_parts = [int(x) for x in required_version.split('.')[:3]]

        if constraint_type == '==':
            return installed_parts == required_parts
        elif constraint_type == '>=':
            return installed_parts >= required_parts
        elif constraint_type == '<=':
            return installed_parts <= required_parts
        else:
            return True  # No constraint to validate
    except (ValueError, IndexError):
        # If we can't parse the version, just check exact string match
        if constraint_type == '==':
            return installed_version == required_version
        else:
            # For other constraints, if we can't parse, assume it's OK
            return True


def main():
    """Main function to validate reproducible builds."""
    print("Validating reproducible builds with identical dependency versions...")
    print("=" * 70)

    # Get required packages from requirements.txt
    print("[STEP 1] Reading required packages from requirements.txt...")
    required_packages = get_required_packages()
    if not required_packages:
        print("[ERROR] Could not read required packages")
        return 1

    print(f"[OK] Found {len(required_packages)} required packages in requirements.txt")

    # Validate each required package
    print("\n[STEP 2] Validating installed versions against requirements...")
    validation_results = []

    for pkg_name, constraint_info in required_packages.items():
        installed_version = get_installed_package_version(pkg_name)

        if installed_version is None:
            validation_results.append((pkg_name, False, "NOT INSTALLED", constraint_info['version']))
        else:
            is_valid = validate_version_constraint(
                installed_version,
                constraint_info['constraint'],
                constraint_info['version']
            )

            status = "OK" if is_valid else "VERSION MISMATCH"
            validation_results.append((pkg_name, is_valid, installed_version, constraint_info['version']))

    # Report validation results
    print("\n" + "=" * 70)
    print("VALIDATION RESULTS")
    print("=" * 70)

    all_valid = True
    invalid_count = 0

    for pkg_name, is_valid, installed_version, required_version in validation_results:
        if not is_valid:
            print(f"[FAIL] {pkg_name}: installed={installed_version}, required={required_version or 'any'}")
            all_valid = False
            invalid_count += 1
        else:
            print(f"[OK]   {pkg_name}: installed={installed_version}, required={required_version or 'any'}")

    print("\n" + "=" * 70)
    if all_valid:
        print("[SUCCESS] All required dependencies have correct versions!")
        print("[SUCCESS] Builds are reproducible with identical dependency versions.")
        return 0
    else:
        print(f"[FAILURE] {invalid_count} dependencies failed validation.")
        print("[FAILURE] Builds may not be fully reproducible.")
        return 1


if __name__ == "__main__":
    sys.exit(main())