default:
    @just --list

# Run unit tests
test:
    uv run pytest

# Check lint rules and formattinge
lint:
    uv run ruff check .
    uv run ruff format --check .

# Auto-fix lint issues and formatting
fmt:
    uv run ruff check --fix .
    uv run ruff format .

# Vendor lambda_handler's runtime dependencies for AWS Lambda (linux/arm64)
build:
    rm -rf infra/build
    uv export --package expense-api-lambda-handler --no-emit-workspace --no-dev --no-hashes -o infra/.build-requirements.txt
    uv pip install --target infra/build -r infra/.build-requirements.txt --python-platform aarch64-manylinux2014 --python-version 3.12
    rm infra/.build-requirements.txt
    cp -r lambda_handler/lambda_handler infra/build/lambda_handler

# Preview infrastructure changes
plan: build
    cd infra && uv run pulumi preview

# Deploy infrastructure changes
deploy: build set-test-user-password
    cd infra && uv run pulumi up

# Destroy all deployed infrastructure
destroy:
    cd infra && uv run pulumi destroy

# Set the Cognito test user's password (prompts, input hidden)
set-test-user-password:
    #!/usr/bin/env bash
    set -euo pipefail
    read -s -p "Test user password: " password
    echo
    cd infra && uv run pulumi config set --secret testUserPassword "$password"

# Set the Cognito test user's password from a local file (first line, no trailing newline)
set-test-user-password-from-file file:
    #!/usr/bin/env bash
    set -euo pipefail
    password="$(head -n1 "{{file}}")"
    cd infra && uv run pulumi config set --secret testUserPassword "$password"
