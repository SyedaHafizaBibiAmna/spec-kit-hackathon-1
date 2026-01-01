# Quickstart: Python Dependency Management

## Prerequisites

- Python 3.11 or higher
- `uv` package manager installed

## Setup

### 1. Install uv package manager
```bash
pip install uv
```

### 2. Clone the repository
```bash
git clone <repository-url>
cd <repository-name>
```

### 3. Navigate to backend directory
```bash
cd backend
```

### 4. Install dependencies using uv
```bash
# Install all dependencies from requirements.txt
uv pip install -r requirements.txt

# Or if using pyproject.toml
uv pip install --system -e .
```

### 5. Verify backend starts successfully
```bash
# Run the backend application
uv run python main.py

# Or with uvicorn for FastAPI apps
uvicorn src.main:app --reload
```

## Managing Dependencies

### Adding new dependencies
1. Add the dependency to `requirements.txt`
2. Install using `uv pip install <package-name>`

### Updating dependencies
```bash
# Update a specific package
uv pip install --upgrade <package-name>

# Install from requirements.txt to sync dependencies
uv pip install -r requirements.txt
```

### Creating a virtual environment
```bash
# Create and activate a virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt
```

## Verification

After installing dependencies, verify that the backend starts successfully by running:

```bash
python -c "import requests, bs4, cohere, qdrant_client, fastapi, pydantic, dotenv; print('All dependencies imported successfully')"
```

## Troubleshooting

### Common Issues

1. **Missing dependencies**: If you get import errors, check that all required packages are listed in `requirements.txt`

2. **Version conflicts**: If you encounter version conflicts, update the specific packages in `requirements.txt`

3. **Virtual environment**: Always use a virtual environment to avoid conflicts with system packages