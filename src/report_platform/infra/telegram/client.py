from __future__ import annotations
import logging
from dataclasses import dataclass
from typing import Optional

import requests
from report_platform.infra.telegram.retry import retry_policy

log = logging.getLogger("report_platform.telegram")

@dataclass
class TelegramClient:
    token: str
    timeout_s: int = 30

    def _api(self, method: str) -> str:
        return f"https://api.telegram.org/bot{self.token}/{method}"

    @retry_policy()
    def send_message(self, text: str, chat_id: Optional[str] = None) -> None:
        r = requests.post(self._api("sendMessage"), json={"chat_id": chat_id, "text": text, "parse_mode": "HTML"}, timeout=self.timeout_s)
        r.raise_for_status()

    @retry_policy()
    def send_file(self, path: str, caption: str = "", chat_id: Optional[str] = None) -> None:
        with open(path, "rb") as f:
            files = {"document": f}
            data = {"chat_id": chat_id, "caption": caption, "parse_mode": "HTML"}
            r = requests.post(self._api("sendDocument"), data=data, files=files, timeout=self.timeout_s)
            r.raise_for_status()
