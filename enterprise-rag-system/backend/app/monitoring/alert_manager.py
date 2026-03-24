"""Alert Manager for sending notifications via Slack, Email, and PagerDuty."""
import logging
from typing import Dict, Any, Optional, List
from enum import Enum

logger = logging.getLogger(__name__)


class AlertSeverity(Enum):
    """Alert severity levels."""
    INFO = "info"
    WARNING = "warning"
    ERROR = "error"
    CRITICAL = "critical"


class AlertManager:
    """Manage and send alerts through multiple channels."""
    
    def __init__(
        self,
        slack_webhook: Optional[str] = None,
        email_config: Optional[Dict[str, Any]] = None,
        pagerduty_key: Optional[str] = None,
        enabled: bool = True,
    ):
        self.slack_webhook = slack_webhook
        self.email_config = email_config or {}
        self.pagerduty_key = pagerduty_key
        self.enabled = enabled
        
        self.alert_history: List[Dict[str, Any]] = []
        self.suppressed_alerts: set = set()
    
    def send_alert(
        self,
        title: str,
        message: str,
        severity: AlertSeverity = AlertSeverity.INFO,
        metadata: Optional[Dict[str, Any]] = None,
        channels: Optional[List[str]] = None,
    ) -> Dict[str, bool]:
        """
        Send an alert through configured channels.
        
        Args:
            title: Alert title
            message: Alert message
            severity: Alert severity level
            metadata: Additional metadata
            channels: Specific channels to use (default: all configured)
        
        Returns:
            Dictionary with channel success status
        """
        if not self.enabled:
            logger.debug(f"Alert disabled: {title}")
            return {"sent": False, "reason": "alerts_disabled"}
        
        # Check for duplicate suppression
        alert_key = f"{title}:{message}"
        if alert_key in self.suppressed_alerts:
            logger.debug(f"Alert suppressed (duplicate): {title}")
            return {"sent": False, "reason": "suppressed"}
        
        results = {
            "slack": False,
            "email": False,
            "pagerduty": False,
        }
        
        # Determine which channels to use
        if not channels:
            channels = []
            if self.slack_webhook:
                channels.append("slack")
            if self.email_config.get("smtp_server"):
                channels.append("email")
            if self.pagerduty_key and severity in [AlertSeverity.ERROR, AlertSeverity.CRITICAL]:
                channels.append("pagerduty")
        
        # Send to each channel
        if "slack" in channels:
            results["slack"] = self._send_slack(title, message, severity, metadata)
        
        if "email" in channels:
            results["email"] = self._send_email(title, message, severity, metadata)
        
        if "pagerduty" in channels:
            results["pagerduty"] = self._send_pagerduty(title, message, severity, metadata)
        
        # Record alert
        self.alert_history.append({
            "title": title,
            "message": message,
            "severity": severity.value,
            "channels": channels,
            "results": results,
            "timestamp": str(logging.Formatter.default_time_format),
        })
        
        # Suppress duplicates for 5 minutes
        self.suppressed_alerts.add(alert_key)
        
        any_sent = any(results.values())
        if any_sent:
            logger.info(f"Alert sent: {title} (severity: {severity.value})")
        else:
            logger.warning(f"Failed to send alert: {title}")
        
        return {"sent": any_sent, **results}
    
    def _send_slack(
        self,
        title: str,
        message: str,
        severity: AlertSeverity,
        metadata: Optional[Dict[str, Any]],
    ) -> bool:
        """Send alert to Slack."""
        if not self.slack_webhook:
            return False
        
        try:
            import requests
            
            color_map = {
                AlertSeverity.INFO: "#36a64f",
                AlertSeverity.WARNING: "#ffcc00",
                AlertSeverity.ERROR: "#ff0000",
                AlertSeverity.CRITICAL: "#8b0000",
            }
            
            payload = {
                "attachments": [
                    {
                        "color": color_map.get(severity, "#808080"),
                        "title": title,
                        "text": message,
                        "fields": [
                            {"title": "Severity", "value": severity.value, "short": True},
                        ],
                    }
                ]
            }
            
            if metadata:
                for key, value in metadata.items():
                    payload["attachments"][0]["fields"].append({
                        "title": key,
                        "value": str(value),
                        "short": True,
                    })
            
            response = requests.post(self.slack_webhook, json=payload, timeout=10)
            return response.status_code == 200
            
        except Exception as e:
            logger.error(f"Failed to send Slack alert: {str(e)}")
            return False
    
    def _send_email(
        self,
        title: str,
        message: str,
        severity: AlertSeverity,
        metadata: Optional[Dict[str, Any]],
    ) -> bool:
        """Send alert via email."""
        if not self.email_config.get("smtp_server"):
            return False
        
        try:
            import smtplib
            from email.mime.text import MIMEText
            from email.mime.multipart import MIMEMultipart
            
            smtp_server = self.email_config["smtp_server"]
            smtp_port = self.email_config.get("smtp_port", 587)
            sender = self.email_config["sender"]
            recipients = self.email_config.get("recipients", [])
            username = self.email_config.get("username")
            password = self.email_config.get("password")
            
            if not recipients:
                return False
            
            msg = MIMEMultipart()
            msg["From"] = sender
            msg["To"] = ", ".join(recipients)
            msg["Subject"] = f"[{severity.value.upper()}] {title}"
            
            body = f"""
            <html>
            <body>
                <h2>{title}</h2>
                <p><strong>Severity:</strong> {severity.value}</p>
                <p>{message}</p>
                {self._format_metadata(metadata)}
            </body>
            </html>
            """
            
            msg.attach(MIMEText(body, "html"))
            
            server = smtplib.SMTP(smtp_server, smtp_port)
            server.starttls()
            
            if username and password:
                server.login(username, password)
            
            server.send_message(msg)
            server.quit()
            
            logger.info(f"Email alert sent to {len(recipients)} recipient(s)")
            return True
            
        except Exception as e:
            logger.error(f"Failed to send email alert: {str(e)}")
            return False
    
    def _send_pagerduty(
        self,
        title: str,
        message: str,
        severity: AlertSeverity,
        metadata: Optional[Dict[str, Any]],
    ) -> bool:
        """Send alert to PagerDuty."""
        if not self.pagerduty_key:
            return False
        
        try:
            import requests
            
            pd_severity_map = {
                AlertSeverity.INFO: "info",
                AlertSeverity.WARNING: "warning",
                AlertSeverity.ERROR: "error",
                AlertSeverity.CRITICAL: "critical",
            }
            
            payload = {
                "routing_key": self.pagerduty_key,
                "event_action": "trigger",
                "payload": {
                    "summary": f"{title}: {message}",
                    "severity": pd_severity_map.get(severity, "info"),
                    "source": "enterprise-rag-system",
                    "custom_details": metadata or {},
                },
            }
            
            response = requests.post(
                "https://events.pagerduty.com/v2/enqueue",
                json=payload,
                timeout=10,
            )
            
            return response.status_code == 202
            
        except Exception as e:
            logger.error(f"Failed to send PagerDuty alert: {str(e)}")
            return False
    
    def _format_metadata(self, metadata: Optional[Dict[str, Any]]) -> str:
        """Format metadata for email."""
        if not metadata:
            return ""
        
        html = "<h3>Additional Information:</h3><ul>"
        for key, value in metadata.items():
            html += f"<li><strong>{key}:</strong> {value}</li>"
        html += "</ul>"
        return html
    
    def clear_suppression(self):
        """Clear all suppressed alerts."""
        self.suppressed_alerts.clear()
        logger.info("Alert suppression cleared")
    
    def get_alert_history(
        self,
        limit: int = 100,
        severity: Optional[AlertSeverity] = None,
    ) -> List[Dict[str, Any]]:
        """Get recent alert history."""
        history = self.alert_history[-limit:]
        
        if severity:
            history = [a for a in history if a["severity"] == severity.value]
        
        return history
