from typing import List

from fastapi import APIRouter, Depends, HTTPException, Response
from sqlalchemy.orm import Session

from app.core.db import get_db
from app.core.security import get_current_user, require_admin
from app.models.listing import Listing
from app.models.price_alert import PriceAlert
from app.schemas.alert import AlertCreate, AlertOut
from app.services import alert_service

router = APIRouter(prefix="/alerts", tags=["alerts"])


@router.post("/", response_model=AlertOut, status_code=201)
async def create_alert(
    payload: AlertCreate,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user),
):
    listing = db.query(Listing).get(payload.listing_id)
    if listing is None or listing.status != "active":
        raise HTTPException(status_code=404, detail="Listing not found")
    return alert_service.create_alert(db, current_user, listing, payload.target_price)


@router.get("/", response_model=List[AlertOut])
async def list_alerts(db: Session = Depends(get_db), current_user=Depends(get_current_user)):
    return alert_service.get_user_alerts(db, current_user.id)


@router.delete("/{alert_id}", status_code=204)
async def delete_alert(
    alert_id: int,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user),
):
    alert = db.query(PriceAlert).get(alert_id)
    if alert is None or alert.user_id != current_user.id:
        raise HTTPException(status_code=404, detail="Alert not found")
    alert_service.delete_alert(db, alert)
    return Response(status_code=204)


@router.post("/run-check", status_code=202)
def trigger_alert_check(current_user=Depends(require_admin)):
    from redis import Redis
    from rq import Queue

    from app.core.config import settings
    from app.workers.price_alerts import check_price_alerts

    q = Queue("alerts", connection=Redis.from_url(settings.REDIS_URL))
    job = q.enqueue(check_price_alerts)
    return {"job_id": job.id}
