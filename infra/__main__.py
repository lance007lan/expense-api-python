"""Skeleton infra for expense-api-python: HTTP API (API Gateway v2) -> Lambda.

NOTE: this only packages the `lambda_handler/` source tree. Third-party
dependencies (fastapi, mangum, ...) still need to be vendored into the
deployment artifact before the Lambda will actually run — e.g. a build step
that pip-installs into a local `build/` dir and zips that alongside
`lambda_handler/`, or switching this to a container-image Lambda. Left as a
follow-up.
"""

import json

import pulumi
import pulumi_aws as aws

app_name = "expense-api"

lambda_role = aws.iam.Role(
    f"{app_name}-lambda-role",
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
    f"{app_name}-lambda-basic-execution",
    role=lambda_role.name,
    policy_arn="arn:aws:iam::aws:policy/service-role/AWSLambdaBasicExecutionRole",
)

lambda_fn = aws.lambda_.Function(
    f"{app_name}-fn",
    role=lambda_role.arn,
    runtime="python3.12",
    architectures=["arm64"],
    handler="lambda_handler.handler.handler",
    code=pulumi.AssetArchive(
        {"lambda_handler": pulumi.FileArchive("../lambda_handler/lambda_handler")}
    ),
    timeout=10,
    memory_size=256,
)

api = aws.apigatewayv2.Api(
    f"{app_name}-http-api",
    protocol_type="HTTP",
)

integration = aws.apigatewayv2.Integration(
    f"{app_name}-lambda-integration",
    api_id=api.id,
    integration_type="AWS_PROXY",
    integration_uri=lambda_fn.arn,
    payload_format_version="2.0",
)

route = aws.apigatewayv2.Route(
    f"{app_name}-default-route",
    api_id=api.id,
    route_key="$default",
    target=integration.id.apply(lambda id: f"integrations/{id}"),
)

stage = aws.apigatewayv2.Stage(
    f"{app_name}-default-stage",
    api_id=api.id,
    name="$default",
    auto_deploy=True,
)

aws.lambda_.Permission(
    f"{app_name}-apigw-invoke-permission",
    action="lambda:InvokeFunction",
    function=lambda_fn.name,
    principal="apigateway.amazonaws.com",
    source_arn=api.execution_arn.apply(lambda arn: f"{arn}/*/*"),
)

pulumi.export("api_url", stage.invoke_url)
pulumi.export("lambda_arn", lambda_fn.arn)
