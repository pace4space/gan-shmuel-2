import logging
import httpx
from ..config import settings
from ..utils.exceptions import BillingServiceError

logger = logging.getLogger(__name__)


class BillingServiceClient:
    def __init__(self) -> None:
        self.base_url = settings.billing_service_url
        self.timeout = settings.billing_service_timeout

    async def create_provider(self, company_name: str) -> str:
        """
        POST /provider to billing service with {"name": company_name}.
        Returns the new provider_id as a string.
        Raises BillingServiceError on any failure.
        """
        url = f"{self.base_url}/provider"
        try:
            async with httpx.AsyncClient(timeout=self.timeout) as client:
                response = await client.post(url, json={"name": company_name})
                if response.status_code == 201:
                    data = response.json()
                    return str(data["id"])
                logger.error(
                    "Billing service returned %s for provider creation: %s",
                    response.status_code,
                    response.text,
                )
                raise BillingServiceError(
                    f"Billing service rejected provider creation "
                    f"(status {response.status_code})"
                )
        except httpx.TimeoutException:
            logger.error("Billing service timed out during provider creation")
            raise BillingServiceError("Billing service timed out")
        except BillingServiceError:
            raise
        except Exception as e:
            logger.error("Unexpected error calling billing service: %s", e)
            raise BillingServiceError(f"Billing service unreachable: {e}")


billing_client = BillingServiceClient()
