# Dockerfile for MCPTools
FROM python:3.11-slim

# Set working directory
WORKDIR /app

# Copy requirements and install dependencies
COPY requirements.txt ./
RUN pip install --no-cache-dir -r requirements.txt

# Copy the package source
COPY . .

# Clean pyc files before installing
RUN find . -name "*.pyc" -delete

# Install mcptools (consider forcing utf-8 if issues persist)
ENV PYTHONUTF8=1
RUN pip install --no-cache-dir .

# Check for null bytes in installed Python files
RUN find /usr/local/lib/python3.11/site-packages/mcptools -name '*.py' -exec sh -c 'grep -qPL "\\\\x00" "{}" || (echo "Null byte detected in {}" && exit 1)' \;

# Use python -m to avoid issues with setuptools-generated entrypoint scripts
ENTRYPOINT ["python", "-m", "mcptools"]
CMD ["full", "--output-dir", "/app/output"]

# --- Below steps commented out for debugging ---
# Test basic python + copied files
# ENTRYPOINT ["python", "-c", "import os; print(os.name)"]
# CMD [] 