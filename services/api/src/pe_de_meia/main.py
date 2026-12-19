from fastapi import FastAPI

from pe_de_meia import transactions

app = FastAPI(title="Pé de Meia")
app.include_router(transactions.router)


@app.get("/health")
async def health() -> dict[str, str]:
    return {"status": "ok"}
