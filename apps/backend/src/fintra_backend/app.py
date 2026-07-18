from fastapi import FastAPI

from fintra_backend.api import create_application_state, create_router

app = FastAPI(title="Fintra Backend", version="0.1.0")
application_state = create_application_state()
app.include_router(create_router(application_state))


@app.get("/health")
def healthcheck() -> dict[str, str]:
    return {"status": "ok"}
