import logging

import requests

from app.core.config import settings

logger = logging.getLogger(__name__)


def push_lead_to_crm(lead):
    payload = {
        "external_id": lead.id,
        "dealer_id": lead.dealer_id,
        "listing_id": lead.listing_id,
        "contact": {
            "name": lead.name,
            "email": lead.email,
            "phone": lead.phone,
        },
        "message": lead.message,
        "source": "automarket-web",
    }
    try:
        resp = requests.post(
            settings.CRM_URL,
            json=payload,
            headers={"X-Api-Key": settings.CRM_API_KEY},
            timeout=settings.CRM_TIMEOUT,
        )
        resp.raise_for_status()
        data = resp.json()
        return data.get("reference")
    except requests.RequestException as exc:
        logger.warning("CRM push failed for lead %s: %s", lead.id, exc)
        return None
    except ValueError:
        logger.warning("CRM returned non-JSON response for lead %s", lead.id)
        return None
