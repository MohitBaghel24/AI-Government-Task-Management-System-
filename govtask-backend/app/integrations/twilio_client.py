"""Twilio adapter for SMS / WhatsApp.

Falls back to a stub that just records messages in-memory when Twilio
credentials are not provided.
"""

from __future__ import annotations

import logging
from dataclasses import dataclass, field
from typing import Protocol

from app.config import get_settings

log = logging.getLogger(__name__)


@dataclass
class SentMessage:
    channel: str
    to: str
    body: str


class TwilioAdapter(Protocol):
    def send_sms(self, phone: str, body: str) -> bool: ...
    def send_whatsapp(self, phone: str, body: str) -> bool: ...


class StubTwilio:
    def __init__(self) -> None:
        self.sent: list[SentMessage] = []

    def send_sms(self, phone: str, body: str) -> bool:
        self.sent.append(SentMessage(channel="sms", to=phone, body=body))
        log.info("[stub-twilio] SMS to %s: %s", phone, body[:80])
        return True

    def send_whatsapp(self, phone: str, body: str) -> bool:
        self.sent.append(SentMessage(channel="whatsapp", to=phone, body=body))
        log.info("[stub-twilio] WA to %s: %s", phone, body[:80])
        return True


class RealTwilio:
    def __init__(self, sid: str, token: str, from_sms: str, from_whatsapp: str) -> None:
        from twilio.rest import Client

        self._client = Client(sid, token)
        self._from_sms = from_sms
        self._from_whatsapp = from_whatsapp

    def send_sms(self, phone: str, body: str) -> bool:
        try:
            self._client.messages.create(body=body, from_=self._from_sms, to=phone)
            return True
        except Exception:  # noqa: BLE001
            log.exception("Twilio SMS failed")
            return False

    def send_whatsapp(self, phone: str, body: str) -> bool:
        try:
            self._client.messages.create(
                body=body,
                from_=f"whatsapp:{self._from_whatsapp}",
                to=f"whatsapp:{phone}",
            )
            return True
        except Exception:  # noqa: BLE001
            log.exception("Twilio WhatsApp failed")
            return False


_stub_singleton = StubTwilio()


def get_twilio() -> TwilioAdapter:
    settings = get_settings()
    if not (
        settings.twilio_account_sid
        and settings.twilio_auth_token
        and settings.twilio_from_sms
        and settings.twilio_from_whatsapp
    ):
        return _stub_singleton
    try:
        return RealTwilio(
            settings.twilio_account_sid,
            settings.twilio_auth_token,
            settings.twilio_from_sms,
            settings.twilio_from_whatsapp,
        )
    except Exception:  # noqa: BLE001
        log.exception("Twilio init failed; using stub")
        return _stub_singleton
