"""Deterministic synthetic seed data (10 tickets, one analyst, knowledge base)."""

import random
from datetime import datetime, timedelta

from sqlalchemy.orm import Session

from app import models
from app.config import settings
from app.security import hash_password

SEED_RANDOM_SEED = 42
BASE_TIME = datetime(2026, 11, 1, 9, 0, 0)

TICKETS = [
    {
        "external_id": "T001",
        "title": "WiFi not working",
        "description": "Unable to connect to office WiFi on the corporate laptop.",
        "symptoms": "No wireless networks listed, authentication prompt loops, no internet.",
        "category": "Network",
        "subcategory": "Connectivity",
        "priority": "High",
        "intent": "Connection Issue",
        "application": "Network",
        "affected_service": "Office WiFi",
        "environment": "Office",
        "assignment_group": "Network Team",
        "status": "resolved",
        "resolution": "Restart router and check network configuration; rejoin the corporate SSID.",
        "reporter": "priya.sharma",
        "baseline_minutes": 180,
        "day_offset": 0,
    },
    {
        "external_id": "T002",
        "title": "Outlook login failure",
        "description": "Unable to log in to Outlook, password rejected repeatedly.",
        "symptoms": "Repeated credential prompts, cached password rejected, mobile mail still syncing.",
        "category": "Application",
        "subcategory": "Email",
        "priority": "High",
        "intent": "Authentication Issue",
        "application": "Outlook",
        "affected_service": "Email Service",
        "environment": "Office",
        "assignment_group": "Messaging Team",
        "status": "resolved",
        "resolution": "Reset Outlook credentials and clear the cached credential manager entry.",
        "reporter": "rahul.verma",
        "baseline_minutes": 240,
        "day_offset": 1,
    },
    {
        "external_id": "T003",
        "title": "Printer not responding",
        "description": "Office floor printer does not print queued documents.",
        "symptoms": "Jobs stuck in queue, printer offline indicator, other users also affected.",
        "category": "Hardware",
        "subcategory": "Printer",
        "priority": "Medium",
        "intent": "Device Issue",
        "application": "Print Service",
        "affected_service": "Print Service",
        "environment": "Office",
        "assignment_group": "Hardware Team",
        "status": "resolved",
        "resolution": "Check printer connection, power-cycle it and clear the print spooler.",
        "reporter": "anita.desai",
        "baseline_minutes": 120,
        "day_offset": 2,
    },
    {
        "external_id": "T004",
        "title": "Password reset",
        "description": "Unable to access account after forgetting the password.",
        "symptoms": "Login rejected, self-service reset link expired.",
        "category": "Access Management",
        "subcategory": "Password",
        "priority": "Medium",
        "intent": "Access Issue",
        "application": "Identity",
        "affected_service": "Password Service",
        "environment": "Office",
        "assignment_group": "Access Team",
        "status": "resolved",
        "resolution": "Use the approved password reset process and verify identity factors.",
        "reporter": "sam.khan",
        "baseline_minutes": 90,
        "day_offset": 3,
    },
    {
        "external_id": "T005",
        "title": "Internet slow",
        "description": "Office internet connection is very slow across the floor.",
        "symptoms": "High latency, video calls dropping, large file downloads timing out.",
        "category": "Network",
        "subcategory": "Connectivity",
        "priority": "Medium",
        "intent": "Performance Issue",
        "application": "Network",
        "affected_service": "Office Internet",
        "environment": "Office",
        "assignment_group": "Network Team",
        "status": "resolved",
        "resolution": "Check network bandwidth, identify saturation and apply QoS rules.",
        "reporter": "neha.gupta",
        "baseline_minutes": 200,
        "day_offset": 5,
    },
    {
        "external_id": "T006",
        "title": "Outlook crashing",
        "description": "Outlook application closes unexpectedly while opening mail.",
        "symptoms": "Application crash on startup, event log shows faulting module, safe mode works.",
        "category": "Application",
        "subcategory": "Email",
        "priority": "High",
        "intent": "Application Failure",
        "application": "Outlook",
        "affected_service": "Email Service",
        "environment": "Office",
        "assignment_group": "Messaging Team",
        "status": "resolved",
        "resolution": "Repair Outlook installation and rebuild the local profile.",
        "reporter": "vikram.rao",
        "baseline_minutes": 300,
        "day_offset": 6,
    },
    {
        "external_id": "T007",
        "title": "VPN connection error",
        "description": "Unable to connect to the company VPN from a remote location.",
        "symptoms": "VPN client stuck at authenticating, error 809, internal sites unreachable.",
        "category": "Network",
        "subcategory": "VPN",
        "priority": "High",
        "intent": "Connection Issue",
        "application": "VPN",
        "affected_service": "VPN Gateway",
        "environment": "Remote",
        "assignment_group": "Network Team",
        "status": "resolved",
        "resolution": "Verify VPN configuration and reinstall the VPN client profile.",
        "reporter": "arjun.mehta",
        "baseline_minutes": 240,
        "day_offset": 8,
    },
    {
        "external_id": "T008",
        "title": "Keyboard not working",
        "description": "External keyboard is not responding after docking the laptop.",
        "symptoms": "No keystrokes registered, USB device not recognised, mouse works.",
        "category": "Hardware",
        "subcategory": "Keyboard",
        "priority": "Low",
        "intent": "Device Issue",
        "application": "Hardware",
        "affected_service": "Peripheral",
        "environment": "Office",
        "assignment_group": "Hardware Team",
        "status": "resolved",
        "resolution": "Check the USB connection and try a different port or replacement keyboard.",
        "reporter": "divya.nair",
        "baseline_minutes": 60,
        "day_offset": 10,
    },
    {
        "external_id": "T009",
        "title": "Account locked",
        "description": "Employee account is locked after multiple failed login attempts.",
        "symptoms": "Account locked message, SSO blocked, cannot access email or intranet.",
        "category": "Access Management",
        "subcategory": "Account",
        "priority": "High",
        "intent": "Access Issue",
        "application": "Identity",
        "affected_service": "Account Service",
        "environment": "Office",
        "assignment_group": "Access Team",
        "status": "resolved",
        "resolution": "Follow the approved account unlock procedure and remind user of lockout policy.",
        "reporter": "karthik.iyer",
        "baseline_minutes": 120,
        "day_offset": 12,
    },
    {
        "external_id": "T010",
        "title": "VPN cannot connect from home",
        "description": "Working from home and the VPN keeps failing to establish a tunnel.",
        "symptoms": "VPN authentication error, tunnel does not come up, remote desktop unreachable.",
        "category": "Network",
        "subcategory": "VPN",
        "priority": "High",
        "intent": "Connection Issue",
        "application": "VPN",
        "affected_service": "VPN Gateway",
        "environment": "Remote",
        "assignment_group": "Network Team",
        "status": "new",
        "resolution": "",
        "reporter": "meera.joshi",
        "baseline_minutes": None,
        "day_offset": 14,
    },
]

KNOWLEDGE = [
    {
        "title": "VPN Connection Troubleshooting",
        "content": (
            "Verify VPN configuration, confirm the gateway hostname, reinstall the "
            "client profile, and test the tunnel on a wired connection."
        ),
        "category": "Network",
        "affected_service": "VPN Gateway",
    },
    {
        "title": "Outlook Login and Credential Reset",
        "content": (
            "Reset Outlook credentials, clear Windows Credential Manager entries, "
            "and re-authenticate the mail profile."
        ),
        "category": "Application",
        "affected_service": "Email Service",
    },
    {
        "title": "Account Lockout Policy",
        "content": (
            "Follow the approved account unlock procedure, verify employee identity, "
            "and remind the user of the lockout threshold."
        ),
        "category": "Access Management",
        "affected_service": "Account Service",
    },
]


def seed_database(db: Session) -> dict:
    rng = random.Random(SEED_RANDOM_SEED)
    created = {"users": 0, "tickets": 0, "knowledge": 0}

    if db.query(models.User).count() == 0:
        password_hash, salt = hash_password(settings.seed_analyst_password)
        db.add(
            models.User(
                username=settings.seed_analyst_username,
                password_hash=password_hash,
                salt=salt,
                role="analyst",
            )
        )
        created["users"] += 1

    if db.query(models.Ticket).count() == 0:
        for item in TICKETS:
            data = dict(item)
            day_offset = data.pop("day_offset")
            created_at = BASE_TIME + timedelta(days=day_offset, hours=rng.randint(0, 6))

            recommendation_at = None
            resolved_at = None
            baseline = data.get("baseline_minutes")

            if data["status"] == "resolved" and baseline:
                recommendation_at = created_at + timedelta(
                    minutes=rng.randint(5, 25)
                )
                factor = round(rng.uniform(0.6, 0.9), 2)
                resolved_at = created_at + timedelta(
                    minutes=max(30, int(baseline * factor))
                )

            db.add(
                models.Ticket(
                    **data,
                    is_synthetic=True,
                    created_at=created_at,
                    recommendation_at=recommendation_at,
                    resolved_at=resolved_at,
                )
            )
            created["tickets"] += 1

    if db.query(models.Knowledge).count() == 0:
        for item in KNOWLEDGE:
            db.add(models.Knowledge(**item))
            created["knowledge"] += 1

    db.commit()
    return created


def main() -> None:
    from app.database import SessionLocal, init_db

    init_db()
    with SessionLocal() as db:
        result = seed_database(db)
    print("Seed complete:", result)


if __name__ == "__main__":
    main()
