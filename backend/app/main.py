from fastapi import FastAPI

from .tasks import latest_health_status

app = FastAPI(title="WeatherAI Backend")


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


@app.get("/api/health")
def api_health() -> dict[str, str]:
    return {"status": "ok", "ingestion_last_run": latest_health_status()}
