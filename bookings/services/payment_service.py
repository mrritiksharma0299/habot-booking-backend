import logging
import uuid

import requests


logger = logging.getLogger(__name__)


def process_payment(amount):
    try:
        transaction_id = f"MOCK-TXN-{uuid.uuid4().hex[:8].upper()}"

        response = requests.post(
            "http://127.0.0.1:8000/api/v1/payments/mock/",
            json={
                "amount": str(amount),
            },
            timeout=5,
        )

        response.raise_for_status()

        result = response.json()

        result["transaction_id"] = transaction_id

        logger.info(
            "Payment service returned status=%s transaction_id=%s amount=%s",
            result.get("status"),
            result.get("transaction_id"),
            amount,
        )

        return result

    except requests.exceptions.Timeout:
        logger.error(
            "Payment service timed out for amount=%s",
            amount,
        )

        return {
            "status": "FAILED",
            "error": "Payment service timed out.",
        }

    except requests.exceptions.RequestException as exc:
        logger.exception(
            "Payment service request failed for amount=%s",
            amount,
        )

        return {
            "status": "FAILED",
            "error": f"Payment service error: {exc}",
        }