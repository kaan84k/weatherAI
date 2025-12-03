import json
from datetime import datetime, timezone
from typing import Any, Dict, List, Optional

import httpx
from celery import Celery
from celery.schedules import crontab
from sqlalchemy import func, select
from sqlalchemy.dialects.postgresql import insert

from .config import settings
from .db import get_session, raw_items

celery_app = Celery(
    "ingestion",
    broker=settings.redis_url,
    backend=settings.redis_url,
)

celery_app.conf.timezone = "UTC"
celery_app.conf.beat_schedule = {
    "ingest-met-bulletins": {
        "task": "app.tasks.ingest_met_bulletins",
        "schedule": crontab(minute=f"*/{settings.ingestion_schedule_minutes}"),
    }
}

def latest_health_status() -> str | None:
    with get_session() as session:
        last_run = session.execute(select(func.max(raw_items.c.ingested_at))).scalar_one_or_none()
    if last_run is None:
        return None
    return last_run.isoformat()


def fetch_bulletins() -> List[Dict[str, Any]]:
    """Fetch and normalize bulletins. Replace with real MET API or scraper."""
    if not settings.met_source_url:
        # placeholder payload to keep pipeline functional until real endpoint is wired
        now = datetime.now(timezone.utc)
        return [
            {
                "source": settings.source_name,
                "url": f"placeholder://met/{int(now.timestamp())}",
                "payload": {"message": "placeholder bulletin", "fetched_at": now.isoformat()},
                "fetched_at": now,
            }
        ]

    with httpx.Client(timeout=10.0) as client:
        response = client.get(settings.met_source_url)
        response.raise_for_status()
        payload = response.json()

    now = datetime.now(timezone.utc)
    if isinstance(payload, list):
        bulletins = payload
    else:
        bulletins = [payload]

    normalized: List[Dict[str, Any]] = []
    for item in bulletins:
        fetched_at = _parse_datetime(item.get("fetched_at"), default=now)
        normalized.append(
            {
                "source": settings.source_name,
                "url": str(item.get("url") or item.get("id") or f"{settings.met_source_url}#{len(normalized)}"),
                "payload": item,
                "fetched_at": fetched_at,
            }
        )
    return normalized


def _parse_datetime(value: Optional[Any], default: datetime) -> datetime:
    if isinstance(value, datetime):
        return value if value.tzinfo else value.replace(tzinfo=timezone.utc)
    if isinstance(value, str):
        try:
            parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
            return parsed if parsed.tzinfo else parsed.replace(tzinfo=timezone.utc)
        except ValueError:
            return default
    return default


@celery_app.task(bind=True, autoretry_for=(Exception,), retry_backoff=True, max_retries=5)
def ingest_met_bulletins(self) -> int:
    bulletins = fetch_bulletins()
    if not bulletins:
        return 0

    inserted = 0
    with get_session() as session:
        for item in bulletins:
            stmt = (
                insert(raw_items)
                .values(
                    source=item["source"],
                    url=item["url"],
                    payload=item["payload"],
                    fetched_at=item["fetched_at"],
                    ingested_at=datetime.now(timezone.utc),
                )
                .on_conflict_do_nothing(index_elements=["url"])
            )
            result = session.execute(stmt)
            inserted += result.rowcount or 0
        session.commit()

    return inserted
