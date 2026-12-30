from fastapi import FastAPI
from fastapi.routing import APIRoute

from pe_de_meia import auth, transactions, users


def operation_id(route: APIRoute) -> str:
    # The frontend's generated client names its functions after these IDs,
    # so list_transactions becomes listTransactions.
    return route.name


app = FastAPI(title="Pé de Meia", generate_unique_id_function=operation_id)
app.include_router(auth.router)
app.include_router(transactions.router)
app.include_router(users.router)


@app.get("/health")
async def health() -> dict[str, str]:
    return {"status": "ok"}
