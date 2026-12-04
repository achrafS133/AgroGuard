"""
alerting.py
===========
Downstream notification system for AgroGuard food-stress alerts.
Sends critical alerts to Microsoft Teams and/or email via Azure Logic Apps
when new high-severity anomalies are detected.

Called after anomaly_detection.py in the daily workflow.
"""

import json
import requests
from datetime import date

# ---------------------------------------------------------------------------
# Configuration — override via Databricks secrets or widgets
# ---------------------------------------------------------------------------
# Microsoft Teams Incoming Webhook URL
TEAMS_WEBHOOK_URL = None  # Set via dbutils.secrets or dbutils.widgets
# Azure Logic Apps HTTP trigger URL (for email routing)
LOGIC_APP_URL = None

# Only alert when Z-score exceeds this threshold
CRITICAL_Z_THRESHOLD = 3.0
# Maximum number of individual alerts to include in a single notification
MAX_ALERTS_IN_MESSAGE = 10


# ---------------------------------------------------------------------------
# Initialisation (Databricks runtime)
# ---------------------------------------------------------------------------
def _load_config():
    """Load webhook URLs from Databricks secrets (safe to fail locally)."""
    global TEAMS_WEBHOOK_URL, LOGIC_APP_URL
    try:
        TEAMS_WEBHOOK_URL = dbutils.secrets.get(scope="agroguard", key="teams-webhook-url")
    except Exception:
        pass
    try:
        LOGIC_APP_URL = dbutils.secrets.get(scope="agroguard", key="logic-app-url")
    except Exception:
        pass


# ---------------------------------------------------------------------------
# Teams Adaptive Card
# ---------------------------------------------------------------------------
def _build_teams_card(alerts: list[dict], summary: dict) -> dict:
    """
    Build a Microsoft Teams Adaptive Card payload summarising the alerts.
    """
    alert_rows = ""
    for a in alerts[:MAX_ALERTS_IN_MESSAGE]:
        alert_rows += (
            f"| {a['commodity']} | {a['market_name']} | "
            f"{a['min_price']:.2f} | **{a['z_score']:.2f}** |\n"
        )

    card = {
        "type": "message",
        "attachments": [
            {
                "contentType": "application/vnd.microsoft.card.adaptive",
                "content": {
                    "$schema": "http://adaptivecards.io/schemas/adaptive-card.json",
                    "type": "AdaptiveCard",
                    "version": "1.4",
                    "body": [
                        {
                            "type": "TextBlock",
                            "size": "Large",
                            "weight": "Bolder",
                            "text": f"🚨 AgroGuard — {summary['total']} Food Stress Alert(s)",
                            "color": "Attention",
                        },
                        {
                            "type": "TextBlock",
                            "text": (
                                f"**Date:** {summary['date']}  \n"
                                f"**Peak Z-score:** {summary['peak_z']:.2f}  \n"
                                f"**Commodities affected:** {summary['commodities']}"
                            ),
                            "wrap": True,
                        },
                        {
                            "type": "TextBlock",
                            "text": (
                                "| Commodity | Market | Price | Z-score |\n"
                                "|-----------|--------|-------|---------|\n"
                                + alert_rows
                            ),
                            "fontType": "Monospace",
                            "wrap": True,
                        },
                    ],
                },
            }
        ],
    }
    return card


# ---------------------------------------------------------------------------
# Senders
# ---------------------------------------------------------------------------
def _send_teams_notification(payload: dict):
    """POST the Adaptive Card to the Teams webhook."""
    if not TEAMS_WEBHOOK_URL:
        print("[Alert] Teams webhook URL not configured — skipping.")
        return
    try:
        resp = requests.post(
            TEAMS_WEBHOOK_URL,
            json=payload,
            headers={"Content-Type": "application/json"},
            timeout=15,
        )
        if resp.status_code in (200, 202):
            print("[Alert] Teams notification sent successfully.")
        else:
            print(f"[Alert] Teams webhook returned {resp.status_code}: {resp.text}")
    except Exception as e:
        print(f"[Alert] Teams notification failed: {e}")


def _send_logic_app_notification(alerts: list[dict], summary: dict):
    """Trigger an Azure Logic App (email / SMS routing)."""
    if not LOGIC_APP_URL:
        print("[Alert] Logic App URL not configured — skipping.")
        return
    try:
        payload = {
            "source": "AgroGuard",
            "severity": "critical" if summary["peak_z"] >= CRITICAL_Z_THRESHOLD else "warning",
            "date": summary["date"],
            "total_alerts": summary["total"],
            "peak_z_score": summary["peak_z"],
            "commodities": summary["commodities"],
            "alerts": alerts[:MAX_ALERTS_IN_MESSAGE],
        }
        resp = requests.post(LOGIC_APP_URL, json=payload, timeout=15)
        if resp.status_code in (200, 202):
            print("[Alert] Logic App triggered successfully.")
        else:
            print(f"[Alert] Logic App returned {resp.status_code}: {resp.text}")
    except Exception as e:
        print(f"[Alert] Logic App trigger failed: {e}")


# ---------------------------------------------------------------------------
# Entry-point
# ---------------------------------------------------------------------------
def send_alerts():
    """
    Query today's food-stress alerts and send notifications if any
    exceed the critical threshold.
    """
    _load_config()

    today = str(date.today())
    df_alerts = spark.sql(f"""
        SELECT commodity, report_date, min_price, z_score, market_name, region
        FROM agroguard.gold.food_stress_alerts
        WHERE report_date = '{today}'
          AND z_score >= {CRITICAL_Z_THRESHOLD}
        ORDER BY z_score DESC
    """)

    rows = [r.asDict() for r in df_alerts.collect()]

    if not rows:
        print(f"[Alert] No critical alerts for {today} (threshold={CRITICAL_Z_THRESHOLD}).")
        return

    summary = {
        "date": today,
        "total": len(rows),
        "peak_z": max(r["z_score"] for r in rows),
        "commodities": ", ".join(sorted({r["commodity"] for r in rows})),
    }

    print(f"[Alert] {summary['total']} critical alert(s) detected — sending notifications...")

    # Teams
    card = _build_teams_card(rows, summary)
    _send_teams_notification(card)

    # Logic App (email / SMS)
    _send_logic_app_notification(rows, summary)


if __name__ == "__main__":
    send_alerts()
