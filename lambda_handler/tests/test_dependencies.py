import asyncio

import pytest
from fastapi import HTTPException
from lambda_handler.dependencies import get_account_email
from starlette.requests import Request


def _request_with_claims(claims: dict) -> Request:
    scope = {
        "type": "http",
        "aws.event": {"requestContext": {"authorizer": {"jwt": {"claims": claims}}}},
    }
    return Request(scope)


def test_get_account_email_reads_email_claim():
    request = _request_with_claims({"email": "user@example.com", "sub": "abc-123"})
    assert asyncio.run(get_account_email(request)) == "user@example.com"


def test_get_account_email_requires_email_claim():
    request = _request_with_claims({"sub": "abc-123"})
    with pytest.raises(HTTPException) as exc_info:
        asyncio.run(get_account_email(request))
    assert exc_info.value.status_code == 401


def test_get_account_email_requires_aws_event():
    request = Request({"type": "http"})
    with pytest.raises(HTTPException) as exc_info:
        asyncio.run(get_account_email(request))
    assert exc_info.value.status_code == 401
