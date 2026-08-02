from fastapi import FastAPI
from fastapi.exceptions import RequestValidationError
from starlette.exceptions import HTTPException as StarletteHTTPException

from lambda_handler.errors import (
    http_exception_handler,
    unhandled_exception_handler,
    validation_exception_handler,
)
from lambda_handler.routers import accounts, categories, expenses

app = FastAPI(title="Expense API")

app.add_exception_handler(StarletteHTTPException, http_exception_handler)
app.add_exception_handler(RequestValidationError, validation_exception_handler)
app.add_exception_handler(Exception, unhandled_exception_handler)

app.include_router(accounts.router, prefix="/v1")
app.include_router(categories.router, prefix="/v1")
app.include_router(expenses.router, prefix="/v1")


@app.get("/health")
async def health():
    return {"status": "ok"}
