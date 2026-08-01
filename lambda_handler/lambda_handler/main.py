from fastapi import FastAPI

from lambda_handler.routers import accounts

app = FastAPI(title="Expense API")

app.include_router(accounts.router)


@app.get("/health")
async def health():
    return {"status": "ok"}
