test_user_secret_name := "expense-api-dev/test-user"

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
deploy: build sync-test-user-secret
    cd infra && uv run pulumi up

# Destroy all deployed infrastructure
destroy:
    cd infra && uv run pulumi destroy

# Create the Cognito test user credentials in AWS Secrets Manager (run once; not managed by Pulumi)
create-test-user-secret:
    #!/usr/bin/env bash
    set -euo pipefail
    read -p "Test user username [testuser@example.com]: " username
    export TEST_USERNAME="${username:-testuser@example.com}"
    read -s -p "Test user password: " password
    echo
    export TEST_PASSWORD="$password"
    secret_json=$(uv run python -c "import json, os; print(json.dumps({'username': os.environ['TEST_USERNAME'], 'password': os.environ['TEST_PASSWORD']}))")
    aws secretsmanager create-secret \
        --name "{{test_user_secret_name}}" \
        --secret-string "$secret_json"

# Sync Cognito test user credentials from Secrets Manager into Pulumi config and the .http env file
sync-test-user-secret:
    #!/usr/bin/env bash
    set -euo pipefail
    secret_json=$(aws secretsmanager get-secret-value \
        --secret-id "{{test_user_secret_name}}" \
        --query SecretString --output text)
    export TEST_USERNAME=$(echo "$secret_json" | uv run python -c "import json, sys; print(json.load(sys.stdin)['username'])")
    export TEST_PASSWORD=$(echo "$secret_json" | uv run python -c "import json, sys; print(json.load(sys.stdin)['password'])")
    export COGNITO_CLIENT_ID=$(cd infra && uv run pulumi stack output cognito_user_pool_client_id)
    api_url=$(cd infra && uv run pulumi stack output api_url)
    export BASE_URL="${api_url%/}"
    (cd infra && uv run pulumi config set --secret testUserPassword "$TEST_PASSWORD")
    uv run python -c "import json, os; from pathlib import Path; p = Path('requests/http-client.private.env.json'); d = json.loads(p.read_text()) if p.exists() else {}; d.setdefault('dev', {}); d['dev']['testUsername'] = os.environ['TEST_USERNAME']; d['dev']['testUserPassword'] = os.environ['TEST_PASSWORD']; d['dev']['cognitoClientId'] = os.environ['COGNITO_CLIENT_ID']; d['dev']['baseUrl'] = os.environ['BASE_URL']; p.write_text(json.dumps(d, indent=2) + chr(10))"
