from fastapi import FastAPI

app = FastAPI(title="Pé de Meia")


@app.get("/health")
async def health() -> dict[str, str]:
    return {"status": "ok"}
