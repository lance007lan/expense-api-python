default:
    @just --list

# Run unit tests
test:
    uv run pytest

# Check lint rules and formatting
lint:
    uv run ruff check .
    uv run ruff format --check .

# Auto-fix lint issues and formatting
fmt:
    uv run ruff check --fix .
    uv run ruff format .

# Preview infrastructure changes
plan:
    cd infra && uv run pulumi preview

# Deploy infrastructure changes
deploy:
    cd infra && uv run pulumi up
