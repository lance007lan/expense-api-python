from fastapi import FastAPI

app = FastAPI(title="Expense API")


@app.get("/health")
async def health():
    return {"status": "ok"}
