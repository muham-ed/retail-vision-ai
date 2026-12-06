"""
RetailVisionAI — Notification & Alert Manager Module.

Provides instant notification alerts for store managers via Telegram Bot API
and generic HTTP Webhooks (Slack, WhatsApp Gateway, etc.).
"""

import json
import logging
import urllib.request
import urllib.parse
from typing import Dict, Any, Optional

logger = logging.getLogger("RetailVisionAI.NotificationManager")


class NotificationManager:
    """Manages event alert dispatches via Telegram and Webhooks."""

    def __init__(
        self,
        telegram_token: Optional[str] = None,
        telegram_chat_id: Optional[str] = None,
        webhook_url: Optional[str] = None,
        dry_run: bool = False
    ):
        self.telegram_token = telegram_token
        self.telegram_chat_id = telegram_chat_id
        self.webhook_url = webhook_url
        self.dry_run = dry_run

    def send_telegram_alert(self, message: str, token: Optional[str] = None, chat_id: Optional[str] = None) -> bool:
        """Sends a text message alert to a Telegram chat."""
        t_token = token or self.telegram_token
        t_chat_id = chat_id or self.telegram_chat_id

        if self.dry_run:
            logger.info(f"[DRY RUN] Telegram Alert (target: {t_chat_id or 'dry_run'}): {message}")
            return True

        if not t_token or not t_chat_id:
            logger.warning("Telegram token or chat_id not provided. Skipping Telegram alert.")
            return False

        url = f"https://api.telegram.org/bot{t_token}/sendMessage"
        payload = {
            "chat_id": t_chat_id,
            "text": message,
            "parse_mode": "Markdown"
        }
        try:
            data = json.dumps(payload).encode("utf-8")
            req = urllib.request.Request(
                url,
                data=data,
                headers={"Content-Type": "application/json"},
                method="POST"
            )
            with urllib.request.urlopen(req, timeout=10) as response:
                if response.status == 200:
                    logger.info("Telegram alert sent successfully.")
                    return True
                else:
                    logger.error(f"Telegram API returned status code {response.status}")
                    return False
        except Exception as e:
            logger.error(f"Failed to send Telegram alert: {e}")
            return False

    def send_webhook_alert(self, payload: Dict[str, Any], url: Optional[str] = None) -> bool:
        """Sends a JSON payload alert to an HTTP Webhook."""
        w_url = url or self.webhook_url

        if self.dry_run:
            logger.info(f"[DRY RUN] Webhook Alert (target: {w_url or 'dry_run'}): {payload}")
            return True

        if not w_url:
            logger.warning("Webhook URL not provided. Skipping Webhook alert.")
            return False

        try:
            data = json.dumps(payload).encode("utf-8")
            req = urllib.request.Request(
                w_url,
                data=data,
                headers={"Content-Type": "application/json"},
                method="POST"
            )
            with urllib.request.urlopen(req, timeout=10) as response:
                if response.status in (200, 201, 202, 204):
                    logger.info("Webhook alert sent successfully.")
                    return True
                else:
                    logger.error(f"Webhook returned status code {response.status}")
                    return False
        except Exception as e:
            logger.error(f"Failed to send Webhook alert: {e}")
            return False

    def trigger_event_alert(self, event_type: str, details: Dict[str, Any]) -> Dict[str, bool]:
        """Formats and dispatches event alerts for store incidents (e.g. Employee Absence, Queue Overflow)."""
        title_map = {
            "employee_absence": "🚨 تنبيه: غياب الموظف عن الكاونتر!",
            "queue_overflow": "⚠️ تنبيه: ازدحام طابور الكاشير!",
            "system_error": "❌ تنبيه: خطأ في الخدمة الكاميرا!",
            "daily_summary": "📊 التقرير اليومي لحركة المتجر"
        }

        header = title_map.get(event_type, f"🔔 تنبيه: {event_type}")
        camera_id = details.get("camera_id", "N/A")
        timestamp = details.get("timestamp", "الآن")
        message_body = details.get("message", json.dumps(details, ensure_ascii=False))

        formatted_msg = (
            f"*{header}*\n"
            f"📷 *الكاميرا:* {camera_id}\n"
            f"🕒 *الوقت:* {timestamp}\n"
            f"📝 *التفاصيل:* {message_body}\n\n"
            f"🤖 *RetailVisionAI Notifications*"
        )

        results = {
            "telegram": self.send_telegram_alert(formatted_msg),
            "webhook": self.send_webhook_alert({
                "event_type": event_type,
                "header": header,
                "camera_id": camera_id,
                "timestamp": timestamp,
                "details": details
            })
        }
        return results


# Default global notification instance
notification_manager = NotificationManager(dry_run=True)
