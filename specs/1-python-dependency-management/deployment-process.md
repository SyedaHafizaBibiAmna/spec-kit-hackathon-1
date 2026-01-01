# Deployment Process Documentation: Python Dependency Management

## Overview

This document describes the deployment process for the RAG Chatbot API backend, focusing on dependency management and ensuring consistent deployments across different environments.

## Prerequisites

- Python 3.11+ installed
- `uv` package manager installed
- Access to the repository with the `requirements.txt` file

## Deployment Steps

### 1. Environment Setup

1. Ensure Python 3.11+ is available:
   ```bash
   python --version
   ```

2. Install or verify `uv` package manager:
   ```bash
   pip install uv
   # or verify installation
   uv --version
   ```

### 2. Clone and Navigate to Project

```bash
git clone <repository-url>
cd <repository-name>/backend
```

### 3. Install Dependencies

```bash
# Install all dependencies from requirements.txt using uv
uv pip install -r requirements.txt
```

### 4. Verify Installation

Run the dependency verification script to ensure all dependencies are correctly installed:

```bash
python verify_dependencies.py
```

This script will:
- Check Python version compatibility
- Verify uv package manager is available
- Test that all required packages can be imported
- Validate that version constraints are satisfied

### 5. Run the Application

Start the FastAPI application:

```bash
# Using uvicorn directly
uvicorn src.main:app --host 0.0.0.0 --port 8000 --reload

# Or run the main application
python -m src.main
```

## Dependency Consistency Verification

To ensure consistent deployments across environments, run the verification script:

```bash
python backend/verify_dependencies.py
```

The script will output a summary indicating whether all checks passed, ensuring that:

- Python version meets requirements (3.11+)
- All required packages are installed
- Version constraints are satisfied
- All packages can be imported successfully

## Troubleshooting

### Missing Dependencies

If the verification script reports missing dependencies:

1. Ensure you're running the installation in the correct directory
2. Verify that `requirements.txt` is present and accessible
3. Check that you have appropriate permissions to install packages

### Version Conflicts

If version conflicts are detected:

1. Update `requirements.txt` with compatible versions
2. Run `uv pip install -r requirements.txt` again
3. Re-run verification script

## Continuous Integration

For CI/CD pipelines, include these steps:

```bash
# Setup
python --version
pip install uv

# Install dependencies
cd backend
uv pip install -r requirements.txt

# Verify dependencies
python verify_dependencies.py

# Run tests (if applicable)
python -m pytest tests/
```

## Security Considerations

- Always use pinned or constrained versions in `requirements.txt`
- Regularly update dependencies to address security vulnerabilities
- Use virtual environments to isolate dependencies
- Scan dependencies for known vulnerabilities using tools like `pip-audit`

## Environment-Specific Configurations

For different deployment environments (development, staging, production), consider:

- Using environment variables for configuration
- Maintaining separate requirements files if needed (e.g., `requirements-dev.txt`)
- Using `.env` files for sensitive configuration values