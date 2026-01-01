# Dependencies with Known Security Vulnerabilities

## Overview

This document identifies the Python dependencies in the RAG Chatbot API backend that have known security vulnerabilities, based on security scanning with pip-audit.

## Direct Dependencies in requirements.txt

All of our direct dependencies from requirements.txt have passed security scanning. The vulnerabilities identified are in transitive dependencies (dependencies of our dependencies).

## Transitive Dependencies with Vulnerabilities

### High-Risk Dependencies

1. **urllib3** (Dependency of requests)
   - Current: 2.3.0
   - Vulnerabilities: CVE-2025-50182, CVE-2025-50181, CVE-2025-66418, CVE-2025-66471
   - Recommended: Update to >= 2.5.0

2. **jinja2** (Dependency of Flask, which is used by FastAPI)
   - Current: 3.1.5
   - Vulnerabilities: CVE-2025-27516
   - Recommended: Update to >= 3.1.6

3. **protobuf** (Dependency of various packages)
   - Current: 5.29.3
   - Vulnerabilities: CVE-2025-4565
   - Recommended: Update to >= 5.29.5

### Medium-Risk Dependencies

4. **requests**
   - Current: 2.32.3
   - Vulnerabilities: CVE-2024-47081
   - Recommended: Update to >= 2.32.4

5. **flask** (Indirect dependency through FastAPI ecosystem)
   - Current: 3.1.0
   - Vulnerabilities: CVE-2025-47278
   - Recommended: Update to >= 3.1.1

6. **werkzeug** (Dependency of Flask)
   - Current: 3.1.3
   - Vulnerabilities: CVE-2025-66221
   - Recommended: Update to >= 3.1.4

7. **keras** (Possible ML library dependency)
   - Current: 3.11.3
   - Vulnerabilities: CVE-2025-12058, CVE-2025-12060
   - Recommended: Update to >= 3.12.0

8. **tornado** (Possible web framework dependency)
   - Current: 6.4.2
   - Vulnerabilities: CVE-2025-47287
   - Recommended: Update to >= 6.5

### Lower-Risk Dependencies

9. **fonttools** (Possible visualization dependency)
   - Current: 4.57.0
   - Vulnerabilities: CVE-2025-66034
   - Recommended: Update to >= 4.60.2

10. **pip** (Development dependency)
    - Current: 24.3.1
    - Vulnerabilities: CVE-2025-8869
    - Recommended: Update to >= 25.3

## Impact Assessment

### Direct Impact on RAG Chatbot API

The vulnerabilities that could most directly impact our application are:
- **urllib3**: Used for HTTP requests, which our application makes when scraping websites and calling external APIs
- **requests**: Also used for HTTP operations in our web scraping functionality
- **jinja2**: If templates are used anywhere in the system (though FastAPI primarily uses JSON)

### Indirect Impact

Other vulnerabilities exist in packages that are dependencies of our dependencies but may still affect our application's security posture.

## Action Priorities

### Immediate (High Priority)
1. Update requests to 2.32.4 or higher
2. Update urllib3 to 2.5.0 or higher
3. Update jinja2 to 3.1.6 or higher

### Short-term (Medium Priority)
1. Update flask to 3.1.1 or higher
2. Update werkzeug to 3.1.4 or higher
3. Update protobuf to 5.29.5 or higher

### Long-term (Monitoring)
1. Monitor for updates to other transitive dependencies
2. Implement dependency update automation where possible
3. Regular security scanning

## Remediation Steps

1. Update requirements.txt with newer versions of packages that directly fix the vulnerabilities
2. Test the application after each update to ensure compatibility
3. Re-run security scans to verify vulnerabilities are resolved
4. Document the update process for future reference

## Verification

After applying updates, run:
```bash
pip-audit
```

This should show fewer or no vulnerabilities, depending on whether the updated versions of our direct dependencies pull in fixed versions of the vulnerable transitive dependencies.