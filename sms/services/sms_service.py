"""Context of the Strategy pattern. It depends only on the SMSProvider
interface, never on Twilio (or any other provider) directly."""
import logging

from ..models import Message
from .providers import ProviderError, SMSProvider, get_provider

logger = logging.getLogger(__name__)


class SMSService:
    def __init__(self, provider: SMSProvider | None = None):
        self._provider = provider
        self._init_error = ""
        if provider is None:
            try:
                self._provider = get_provider()
            except ProviderError as exc:
                self._init_error = str(exc)

    @property
    def provider_name(self) -> str:
        return self._provider.name if self._provider else "unconfigured"

    def send_message(self, to_number: str, body: str) -> Message:
        """Send through the active strategy and record the result in the database."""
        if self._provider is None:
            return Message.objects.create(
                to_number=to_number, body=body, provider="unconfigured",
                status=Message.Status.FAILED, error=self._init_error,
            )
        try:
            message_id = self._provider.send(to_number, body)
            status, error = Message.Status.SENT, ""
        except ProviderError as exc:
            message_id, status, error = "", Message.Status.FAILED, str(exc)
            logger.warning("SMS to %s failed: %s", to_number, exc)
        return Message.objects.create(
            to_number=to_number, body=body, provider=self._provider.name,
            status=status, provider_message_id=message_id, error=error,
        )
