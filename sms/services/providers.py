"""STRATEGY PATTERN
==================
`SMSProvider` is the Strategy interface. `TwilioProvider` and `ConsoleProvider`
are interchangeable concrete strategies. `get_provider()` is a small factory
that selects the strategy from the SMS_PROVIDER environment variable.

To add a new provider (e.g. Semaphore, Vonage) create one new class that
implements `send()` and register it in `PROVIDERS`. No view or service code changes.
"""
import logging
import os
from abc import ABC, abstractmethod

logger = logging.getLogger(__name__)


class ProviderError(Exception):
    """Raised by a provider when a message cannot be sent."""


class SMSProvider(ABC):
    """Strategy interface: every provider must implement send()."""

    name = "base"

    @abstractmethod
    def send(self, to: str, body: str) -> str:
        """Send an SMS and return the provider's message id."""


class TwilioProvider(SMSProvider):
    """Concrete strategy: real SMS through the Twilio API."""

    name = "twilio"

    def __init__(self):
        try:
            self.account_sid = os.environ["TWILIO_ACCOUNT_SID"]
            self.auth_token = os.environ["TWILIO_AUTH_TOKEN"]
            self.from_number = os.environ["TWILIO_FROM_NUMBER"]
        except KeyError as exc:
            raise ProviderError(f"Missing Twilio setting: {exc.args[0]}") from exc

    def send(self, to, body):
        from twilio.base.exceptions import TwilioException
        from twilio.rest import Client

        try:
            client = Client(self.account_sid, self.auth_token)
            message = client.messages.create(to=to, from_=self.from_number, body=body)
        except TwilioException as exc:
            raise ProviderError(str(exc)) from exc
        return message.sid


class ConsoleProvider(SMSProvider):
    """Concrete strategy: prints the SMS to the container logs (no cost, safe for demos/tests)."""

    name = "console"

    def send(self, to, body):
        logger.info("[CONSOLE SMS] to=%s body=%s", to, body)
        return f"console-{abs(hash((to, body))) % 10**8:08d}"


PROVIDERS = {
    "twilio": TwilioProvider,
    "console": ConsoleProvider,
}


def get_provider() -> SMSProvider:
    """Factory: choose a strategy based on the SMS_PROVIDER env variable."""
    name = os.getenv("SMS_PROVIDER", "console").strip().lower()
    try:
        return PROVIDERS[name]()
    except KeyError as exc:
        raise ProviderError(f"Unknown SMS_PROVIDER '{name}'. Choose: {', '.join(PROVIDERS)}") from exc
