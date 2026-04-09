# =============================================================================
# utils.py — Utility functions: CSV export, chart helpers, constants
# =============================================================================

import csv
import io
from datetime import date, timedelta

# ── Constants ────────────────────────────────────────────────────────────────

SUBJECTS = [
    "Mathematics",
    "Physics",
    "Chemistry",
    "Computer Science",
    "English",
    "Data Structures",
    "Algorithms",
    "Operating Systems",
    "Database Systems",
    "Software Engineering",
]

ENGAGEMENT_FLAGS = [
    "Active Participation",
    "Late Submission",
    "Excellent Performance",
    "Needs Improvement",
    "Absent Without Notice",
    "Extra Credit Submitted",
    "Disruptive Behaviour",
    "Outstanding Question",
    "Peer Tutoring",
    "Project Milestone Met",
]

STATUS_OPTIONS = ["Present", "Absent"]


# ── Date helpers ─────────────────────────────────────────────────────────────

def today_str() -> str:
    """Return today's date as YYYY-MM-DD string."""
    return date.today().isoformat()


def date_range(days: int = 30):
    """Return a list of YYYY-MM-DD strings for the last `days` days."""
    end   = date.today()
    start = end - timedelta(days=days)
    result = []
    current = start
    while current <= end:
        result.append(current.isoformat())
        current += timedelta(days=1)
    return result


# ── CSV export helpers ───────────────────────────────────────────────────────

def records_to_csv(records: list[dict]) -> bytes:
    """
    Convert a list of dicts to a UTF-8 encoded CSV byte string,
    suitable for st.download_button.
    """
    if not records:
        return b""
    output  = io.StringIO()
    writer  = csv.DictWriter(output, fieldnames=records[0].keys())
    writer.writeheader()
    writer.writerows(records)
    return output.getvalue().encode("utf-8")


def attendance_csv(records: list[dict]) -> bytes:
    """Export attendance records to CSV bytes."""
    return records_to_csv(records)


def engagement_csv(records: list[dict]) -> bytes:
    """Export engagement records to CSV bytes."""
    return records_to_csv(records)


# ── Colour palette for charts ────────────────────────────────────────────────

CHART_COLORS = {
    "present":  "#22c55e",   # green
    "absent":   "#ef4444",   # red
    "neutral":  "#6366f1",   # indigo
    "warning":  "#f59e0b",   # amber
    "info":     "#38bdf8",   # sky-blue
}


def attendance_color(pct: float) -> str:
    """Return a colour string based on attendance percentage."""
    if pct >= 75:
        return CHART_COLORS["present"]
    elif pct >= 50:
        return CHART_COLORS["warning"]
    else:
        return CHART_COLORS["absent"]
