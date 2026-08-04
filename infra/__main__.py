import json

import pulumi
import pulumi_aws as aws

app_name = "expense-api"
env = pulumi.get_stack()
resource_prefix = f"{app_name}-{env}"
config = pulumi.Config()

# Single-table design, all entities scoped under an account partition.
# See README.md "DynamoDB single-table design" for the full access-pattern rationale.
# GSIs are omitted for now and can be added later once query patterns need them.
table = aws.dynamodb.Table(
    f"{resource_prefix}-table",
    billing_mode="PAY_PER_REQUEST",
    hash_key="pk",
    range_key="sk",
    attributes=[
        aws.dynamodb.TableAttributeArgs(name="pk", type="S"),
        aws.dynamodb.TableAttributeArgs(name="sk", type="S"),
    ],
)

# Cognito user pool for API auth. Login happens via USER_PASSWORD_AUTH
# (direct username/password -> tokens through the InitiateAuth API), not a
# Hosted UI redirect flow, since there's no frontend to redirect to yet.
# The resulting tokens are standard JWTs validated by the API Gateway
# JWT authorizer below.
user_pool = aws.cognito.UserPool(
    f"{resource_prefix}-user-pool",
    username_attributes=["email"],
    auto_verified_attributes=["email"],
)

user_pool_client = aws.cognito.UserPoolClient(
    f"{resource_prefix}-user-pool-client",
    user_pool_id=user_pool.id,
    generate_secret=False,
    explicit_auth_flows=["ALLOW_USER_PASSWORD_AUTH", "ALLOW_REFRESH_TOKEN_AUTH"],
)

# Dev/test user so there's something to log in as right after deploy.
# Set with: pulumi config set --secret testUserPassword <value>
test_user = aws.cognito.User(
    f"{resource_prefix}-test-user",
    user_pool_id=user_pool.id,
    username="testuser@example.com",
    password=config.require_secret("testUserPassword"),
    attributes={"email": "testuser@example.com", "email_verified": "true"},
    message_action="SUPPRESS",
)

lambda_role = aws.iam.Role(
    f"{resource_prefix}-lambda-role",
    assume_role_policy=json.dumps(
        {
            "Version": "2012-10-17",
            "Statement": [
                {
                    "Action": "sts:AssumeRole",
                    "Effect": "Allow",
                    "Principal": {"Service": "lambda.amazonaws.com"},
                }
            ],
        }
    ),
)

aws.iam.RolePolicyAttachment(
    f"{resource_prefix}-lambda-basic-execution",
    role=lambda_role.name,
    policy_arn="arn:aws:iam::aws:policy/service-role/AWSLambdaBasicExecutionRole",
)

aws.iam.RolePolicy(
    f"{resource_prefix}-lambda-table-access",
    role=lambda_role.id,
    policy=table.arn.apply(
        lambda arn: json.dumps(
            {
                "Version": "2012-10-17",
                "Statement": [
                    {
                        "Effect": "Allow",
                        "Action": [
                            "dynamodb:GetItem",
                            "dynamodb:PutItem",
                            "dynamodb:UpdateItem",
                            "dynamodb:DeleteItem",
                            "dynamodb:Query",
                        ],
                        "Resource": arn,
                    }
                ],
            }
        )
    ),
)

lambda_fn = aws.lambda_.Function(
    f"{resource_prefix}-fn",
    role=lambda_role.arn,
    runtime="python3.12",
    architectures=["arm64"],
    handler="lambda_handler.handler.handler",
    code=pulumi.FileArchive("build"),
    environment=aws.lambda_.FunctionEnvironmentArgs(
        variables={"TABLE_NAME": table.name},
    ),
    timeout=10,
    memory_size=256,
)

api = aws.apigatewayv2.Api(
    f"{resource_prefix}-http-api",
    protocol_type="HTTP",
)

integration = aws.apigatewayv2.Integration(
    f"{resource_prefix}-lambda-integration",
    api_id=api.id,
    integration_type="AWS_PROXY",
    integration_uri=lambda_fn.arn,
    payload_format_version="2.0",
)

authorizer = aws.apigatewayv2.Authorizer(
    f"{resource_prefix}-cognito-authorizer",
    api_id=api.id,
    authorizer_type="JWT",
    identity_sources=["$request.header.Authorization"],
    jwt_configuration=aws.apigatewayv2.AuthorizerJwtConfigurationArgs(
        audiences=[user_pool_client.id],
        issuer=user_pool.endpoint.apply(lambda endpoint: f"https://{endpoint}"),
    ),
)

route = aws.apigatewayv2.Route(
    f"{resource_prefix}-default-route",
    api_id=api.id,
    route_key="$default",
    target=integration.id.apply(lambda id: f"integrations/{id}"),
)

create_account_route = aws.apigatewayv2.Route(
    f"{resource_prefix}-create-account-route",
    api_id=api.id,
    route_key="POST /v1/accounts",
    target=integration.id.apply(lambda id: f"integrations/{id}"),
    authorization_type="JWT",
    authorizer_id=authorizer.id,
)

add_category_route = aws.apigatewayv2.Route(
    f"{resource_prefix}-add-category-route",
    api_id=api.id,
    route_key="POST /v1/accounts/categories",
    target=integration.id.apply(lambda id: f"integrations/{id}"),
    authorization_type="JWT",
    authorizer_id=authorizer.id,
)

remove_category_route = aws.apigatewayv2.Route(
    f"{resource_prefix}-remove-category-route",
    api_id=api.id,
    route_key="DELETE /v1/accounts/categories/{name}",
    target=integration.id.apply(lambda id: f"integrations/{id}"),
    authorization_type="JWT",
    authorizer_id=authorizer.id,
)

add_expense_route = aws.apigatewayv2.Route(
    f"{resource_prefix}-add-expense-route",
    api_id=api.id,
    route_key="POST /v1/accounts/expenses",
    target=integration.id.apply(lambda id: f"integrations/{id}"),
    authorization_type="JWT",
    authorizer_id=authorizer.id,
)

stage = aws.apigatewayv2.Stage(
    f"{resource_prefix}-default-stage",
    api_id=api.id,
    name="$default",
    auto_deploy=True,
)

aws.lambda_.Permission(
    f"{resource_prefix}-apigw-invoke-permission",
    action="lambda:InvokeFunction",
    function=lambda_fn.name,
    principal="apigateway.amazonaws.com",
    source_arn=api.execution_arn.apply(lambda arn: f"{arn}/*/*"),
)

pulumi.export("api_url", stage.invoke_url)
pulumi.export("lambda_arn", lambda_fn.arn)
pulumi.export("table_name", table.name)
pulumi.export("cognito_user_pool_id", user_pool.id)
pulumi.export("cognito_user_pool_client_id", user_pool_client.id)
