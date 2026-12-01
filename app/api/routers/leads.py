from typing import List, Optional

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.core.db import get_db
from app.core.security import get_current_user_optional, require_dealer
from app.schemas.lead import LeadCreate, LeadOut, LeadStatusUpdate
from app.services.crm_client import push_lead_to_crm
from app.services.lead_service import LeadService

router = APIRouter(prefix="/leads", tags=["leads"])


@router.post("/", response_model=LeadOut, status_code=201)
async def create_lead(
    payload: LeadCreate,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user_optional),
):
    service = LeadService(db)
    lead = service.create(payload, user=current_user)
    if lead is None:
        raise HTTPException(status_code=404, detail="Listing not found or no longer available")

    crm_ref = push_lead_to_crm(lead)
    if crm_ref:
        lead = service.attach_crm_reference(lead, crm_ref)
    return lead


@router.get("/", response_model=List[LeadOut])
def list_my_leads(
    status: Optional[str] = None,
    db: Session = Depends(get_db),
    current_user=Depends(require_dealer),
):
    if current_user.dealer_id is None:
        return []
    return LeadService(db).for_dealer(current_user.dealer_id, status=status)


@router.patch("/{lead_id}", response_model=LeadOut)
def update_lead_status(
    lead_id: int,
    body: LeadStatusUpdate,
    db: Session = Depends(get_db),
    current_user=Depends(require_dealer),
):
    service = LeadService(db)
    lead = service.get(lead_id)
    if lead is None:
        raise HTTPException(status_code=404, detail="Lead not found")
    if current_user.role != "admin" and lead.dealer_id != current_user.dealer_id:
        raise HTTPException(status_code=403, detail="Not your lead")
    return service.update_status(lead, body.status)
