import os
import sys
import django
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings")
django.setup()

from civic.models import Issue, Verification  # noqa: E402

app = FastAPI(
    title="CivicTrace Intelligence & Analytics API",
    description="High-performance analytical microservice for municipal reporting and recurring civic failure detection.",
    version="1.1.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/")
def root():
    return {
        "service": "CivicTrace Analytics Engine",
        "status": "online",
        "documentation": "/docs"
    }


@app.get("/api/summary")
def get_civic_summary():
    """Live analytics: Total issues, resolution metrics, and category counts."""
    total = Issue.objects.count()
    resolved = Issue.objects.filter(status="Resolved").count()
    in_progress = Issue.objects.filter(status="In Progress").count()
    submitted = Issue.objects.filter(status="Submitted").count()

    categories = {}
    for issue_type, _ in Issue.ISSUE_TYPES:
        count = Issue.objects.filter(issue_type=issue_type).count()
        if count > 0:
            categories[issue_type] = count

    total_verifications = Verification.objects.count()
    verified_fixed = Verification.objects.filter(status="Fixed").count()
    still_broken = Verification.objects.filter(status="Still Broken").count()

    resolution_rate = round((resolved / total * 100), 1) if total > 0 else 0

    return {
        "total_reports": total,
        "submitted": submitted,
        "in_progress": in_progress,
        "resolved": resolved,
        "resolution_rate_percent": resolution_rate,
        "categories_breakdown": categories,
        "citizen_verifications": {
            "total": total_verifications,
            "confirmed_fixed": verified_fixed,
            "reported_still_broken": still_broken
        }
    }


@app.get("/api/recurring-hotspots")
def get_recurring_hotspots():
    """Detects chronic spots with recurring infrastructure failures."""
    all_issues = Issue.objects.all()
    seen_locations = set()
    hotspots = []

    for issue in all_issues:
        loc_key = issue.location.strip().lower()
        if loc_key not in seen_locations and issue.is_recurring():
            seen_locations.add(loc_key)
            hotspots.append({
                "location": issue.location,
                "issue_type": issue.issue_type,
                "incident_count": issue.recurring_count(),
                "latitude": issue.latitude,
                "longitude": issue.longitude,
                "current_status": issue.status
            })

    return {
        "chronic_hotspots_count": len(hotspots),
        "hotspots": hotspots
    }


@app.get("/api/map-issues")
def get_map_issues():
    """Returns all geo-tagged issues for the interactive hotspot map."""
    geo_issues = Issue.objects.exclude(latitude__isnull=True).exclude(longitude__isnull=True)
    pins = []

    for issue in geo_issues:
        pins.append({
            "id": issue.id,
            "issue_type": issue.issue_type,
            "location": issue.location,
            "status": issue.status,
            "latitude": issue.latitude,
            "longitude": issue.longitude,
            "is_recurring": issue.is_recurring(),
            "recurring_count": issue.recurring_count()
        })

    return {
        "total_pinned": len(pins),
        "pins": pins
    }