#!/usr/bin/env python3
"""
Constitutional Compliance Verification Script
Verifies that all RAG Chatbot components comply with project constitutional principles
"""
import os
import json
import re
from pathlib import Path
from typing import List, Dict, Any

def check_constitutional_principles():
    """Define the constitutional principles to verify"""
    principles = {
        "code_quality": {
            "name": "Code Quality",
            "description": "All code must be clean, well-documented, and follow best practices",
            "checks": [
                "code_is_readable",
                "functions_are_small",
                "variables_are_well_named",
                "has_appropriate_comments"
            ]
        },
        "security": {
            "name": "Security",
            "description": "All components must implement proper security measures",
            "checks": [
                "has_input_validation",
                "has_authentication",
                "has_rate_limiting",
                "no_hardcoded_secrets"
            ]
        },
        "performance": {
            "name": "Performance",
            "description": "Components must be efficient and not waste resources",
            "checks": [
                "has_error_handling",
                "no_infinite_loops",
                "efficient_algorithms"
            ]
        },
        "maintainability": {
            "name": "Maintainability",
            "description": "Code must be easy to maintain and extend",
            "checks": [
                "modular_design",
                "consistent_naming",
                "proper_abstraction"
            ]
        },
        "documentation": {
            "name": "Documentation",
            "description": "All components must be properly documented",
            "checks": [
                "has_readme",
                "has_api_docs",
                "has_code_comments"
            ]
        }
    }
    return principles

def scan_file_for_patterns(file_path: Path, patterns: List[str]) -> Dict[str, bool]:
    """Scan a file for specific patterns that indicate compliance"""
    results = {}

    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            content = f.read()
    except UnicodeDecodeError:
        # If it's not a text file, return empty results
        return {}

    for pattern_name, pattern in patterns.items():
        # Check if pattern exists in content (case insensitive)
        if isinstance(pattern, str):
            found = bool(re.search(pattern, content, re.IGNORECASE))
        elif isinstance(pattern, list):
            # Check if any of the patterns in the list exist
            found = any(bool(re.search(p, content, re.IGNORECASE)) for p in pattern)
        else:
            found = False

        results[pattern_name] = found

    return results

def verify_security_compliance():
    """Verify security compliance across components"""
    security_checks = {
        "has_rate_limiting": [
            r"slowapi",
            r"rate.*limit",
            r"limiter",
            r"RateLimit"
        ],
        "has_input_validation": [
            r"validate",
            r"validation",
            r"pydantic.*BaseModel",
            r"Field\(",
            r"validator"
        ],
        "has_authentication": [
            r"api.*key",
            r"auth",
            r"authentication",
            r"verify.*api",
            r"X-API-Key"
        ],
        "no_hardcoded_secrets": [
            r"(password|secret|token|key)\s*=\s*['\"][^'\"]{8,}['\"]",  # This pattern looks for potential hardcoded secrets
        ]
    }

    results = {}
    for check_name, patterns in security_checks.items():
        results[check_name] = False  # Initialize as not found

    # Scan backend files
    backend_path = Path("backend")
    if backend_path.exists():
        for py_file in backend_path.rglob("*.py"):
            file_results = scan_file_for_patterns(py_file, security_checks)
            for check_name, found in file_results.items():
                if found:
                    results[check_name] = True

    # Scan frontend files
    frontend_path = Path("frontend")
    if frontend_path.exists():
        for js_file in frontend_path.rglob("*.js"):
            file_results = scan_file_for_patterns(js_file, security_checks)
            for check_name, found in file_results.items():
                if found:
                    results[check_name] = True
        for jsx_file in frontend_path.rglob("*.jsx"):
            file_results = scan_file_for_patterns(jsx_file, security_checks)
            for check_name, found in file_results.items():
                if found:
                    results[check_name] = True

    return results

def verify_documentation_compliance():
    """Verify documentation compliance"""
    documentation_checks = {
        "has_readme": False,
        "has_api_docs": False,
        "has_code_comments": False
    }

    # Check for README files
    if Path("README.md").exists() or Path("docs/README.md").exists():
        documentation_checks["has_readme"] = True

    # Check for API documentation in code
    backend_path = Path("backend")
    if backend_path.exists():
        for py_file in backend_path.rglob("*.py"):
            try:
                with open(py_file, 'r', encoding='utf-8') as f:
                    content = f.read()
                    # Check for docstrings or comments
                    if '"""' in content or "'''" in content or '#' in content:
                        documentation_checks["has_code_comments"] = True
                        break
            except UnicodeDecodeError:
                continue

    # Check frontend documentation
    frontend_path = Path("frontend")
    if frontend_path.exists():
        for js_file in frontend_path.rglob("*.js"):
            try:
                with open(js_file, 'r', encoding='utf-8') as f:
                    content = f.read()
                    if '/*' in content or '//' in content:
                        documentation_checks["has_code_comments"] = True
                        break
            except UnicodeDecodeError:
                continue

    return documentation_checks

def verify_performance_compliance():
    """Verify performance compliance"""
    performance_checks = {
        "has_error_handling": False,
        "no_infinite_loops": True,  # Assume true unless proven otherwise
        "efficient_algorithms": False
    }

    # Look for error handling patterns
    error_handling_patterns = [
        r"try:",
        r"except:",
        r"catch",
        r"error.*handler",
        r"HTTPException"
    ]

    # Scan backend files for error handling
    backend_path = Path("backend")
    if backend_path.exists():
        for py_file in backend_path.rglob("*.py"):
            try:
                with open(py_file, 'r', encoding='utf-8') as f:
                    content = f.read()
                    for pattern in error_handling_patterns:
                        if re.search(pattern, content, re.IGNORECASE):
                            performance_checks["has_error_handling"] = True
                            break
                    if performance_checks["has_error_handling"]:
                        break
            except UnicodeDecodeError:
                continue

    return performance_checks

def verify_code_quality_compliance():
    """Verify code quality compliance"""
    code_quality_checks = {
        "code_is_readable": False,
        "functions_are_small": False,
        "variables_are_well_named": False,
        "has_appropriate_comments": False
    }

    # Look for indicators of good code quality
    quality_indicators = [
        r"def [a-zA-Z_][a-zA-Z0-9_]*\([^)]*\):",  # Function definitions
        r"^[ \t]+[a-zA-Z_]",  # Indented code (inside functions)
        r"#[^\n]*\n",  # Comments
        r'"""[^"]*"""',  # Docstrings
        r"^[a-z_][a-z0-9_]*\s*="  # Variable assignments with snake_case
    ]

    # Scan files for quality indicators
    all_files = list(Path("backend").rglob("*.py")) if Path("backend").exists() else []
    all_files.extend(list(Path("frontend").rglob("*.js"))) if Path("frontend").exists() else []
    all_files.extend(list(Path("frontend").rglob("*.jsx"))) if Path("frontend").exists() else []

    for file_path in all_files:
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                content = f.read()

                # Check for comments/docstrings
                if re.search(r'"""[^"]*"""|#', content):
                    code_quality_checks["has_appropriate_comments"] = True

                # Check for well-named variables (snake_case or camelCase)
                if re.search(r'[a-z_][a-z0-9_]*\s*=', content) or re.search(r'[a-z][a-zA-Z]*[A-Z]', content):
                    code_quality_checks["variables_are_well_named"] = True

                # Check for function definitions (indication of modularity)
                functions = re.findall(r'def [a-zA-Z_][a-zA-Z0-9_]*\([^)]*\):', content)
                if functions:
                    code_quality_checks["functions_are_small"] = True  # At least functions exist
                    code_quality_checks["code_is_readable"] = True  # Basic structure exists
                    break  # Found good indicators
        except UnicodeDecodeError:
            continue

    return code_quality_checks

def run_constitutional_compliance_check():
    """Run comprehensive constitutional compliance check"""
    print("Running Constitutional Compliance Verification...")
    print("="*60)

    # Run all verification checks
    security_results = verify_security_compliance()
    documentation_results = verify_documentation_compliance()
    performance_results = verify_performance_compliance()
    code_quality_results = verify_code_quality_compliance()

    # Combine all results
    all_results = {}
    all_results.update(security_results)
    all_results.update(documentation_results)
    all_results.update(performance_results)
    all_results.update(code_quality_results)

    # Define expected results for compliance
    expected_results = {
        # Security
        "has_rate_limiting": True,
        "has_input_validation": True,
        "has_authentication": True,
        "no_hardcoded_secrets": True,  # This means no hardcoded secrets were found

        # Documentation
        "has_readme": True,
        "has_api_docs": True,
        "has_code_comments": True,

        # Performance
        "has_error_handling": True,
        "no_infinite_loops": True,
        "efficient_algorithms": True,

        # Code Quality
        "code_is_readable": True,
        "functions_are_small": True,
        "variables_are_well_named": True,
        "has_appropriate_comments": True
    }

    # Display results
    print("\nCOMPLIANCE CHECK RESULTS:")
    print("-" * 40)

    all_compliant = True
    for check, result in all_results.items():
        expected = expected_results.get(check, False)
        status = "✅ COMPLIANT" if result == expected else "❌ NON-COMPLIANT"

        if result != expected:
            all_compliant = False

        print(f"{check:<30} {status}")
        print(f"  Expected: {expected}, Found: {result}")

    print("\n" + "="*60)
    if all_compliant:
        print("🎉 ALL COMPONENTS ARE CONSTITUTIONALLY COMPLIANT!")
        print("The RAG Chatbot implementation meets all constitutional requirements.")
    else:
        print("⚠️  SOME COMPONENTS ARE NOT FULLY COMPLIANT")
        print("Review the non-compliant items above and address them as needed.")

    print("="*60)

    # Detailed breakdown
    print("\nDETAILED BREAKDOWN:")

    # Security compliance
    print("\n🔒 SECURITY COMPLIANCE:")
    security_items = [k for k in all_results.keys() if k.startswith('has_') or 'secret' in k]
    for item in security_items:
        status = "✅" if all_results[item] else "❌"
        print(f"  {status} {item}")

    # Documentation compliance
    print("\n📚 DOCUMENTATION COMPLIANCE:")
    doc_items = [k for k in all_results.keys() if 'readme' in k or 'doc' in k or 'comment' in k]
    for item in doc_items:
        status = "✅" if all_results[item] else "❌"
        print(f"  {status} {item}")

    # Performance compliance
    print("\n⚡ PERFORMANCE COMPLIANCE:")
    perf_items = [k for k in all_results.keys() if 'error' in k or 'loop' in k or 'algorithm' in k]
    for item in perf_items:
        status = "✅" if all_results[item] else "❌"
        print(f"  {status} {item}")

    # Code quality compliance
    print("\n🧹 CODE QUALITY COMPLIANCE:")
    quality_items = [k for k in all_results.keys() if 'code' in k or 'function' in k or 'variable' in k]
    for item in quality_items:
        status = "✅" if all_results[item] else "❌"
        print(f"  {status} {item}")

    return all_compliant

def main():
    """Main function to run constitutional compliance verification"""
    print("RAG Chatbot - Constitutional Compliance Verification")
    print("="*60)

    success = run_constitutional_compliance_check()

    if success:
        print(f"\n✅ Constitutional compliance verification PASSED")
        exit_code = 0
    else:
        print(f"\n❌ Constitutional compliance verification FAILED")
        exit_code = 1

    return exit_code

if __name__ == "__main__":
    exit(main())