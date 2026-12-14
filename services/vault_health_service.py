
from collections import defaultdict

from services.vault_service import get_all_password_entries
from security.password_analyzer import analyze_password


# =========================================================
# CONFIGURATION
# =========================================================

WEAK_PASSWORD_SCORE = 50
STRONG_PASSWORD_SCORE = 70


# =========================================================
# VAULT HEALTH ANALYSIS
# =========================================================

def analyze_vault_health(entries=None):
    """
    Analyze saved vault credentials.

    The report never includes plaintext passwords.
    """

    if entries is None:
        entries = get_all_password_entries()

    if not isinstance(entries, list):
        raise TypeError("Entries must be provided as a list.")

    total_entries = len(entries)

    weak_entries = []
    reused_password_map = defaultdict(list)

    strong_count = 0
    moderate_count = 0
    weak_count = 0

    for entry in entries:
        if not isinstance(entry, dict):
            raise TypeError("Every entry must be a dictionary.")

        required_fields = {
            "id",
            "title",
            "password",
        }

        if not required_fields.issubset(entry):
            raise ValueError("An entry is missing required fields.")

        password = entry["password"]

        if not isinstance(password, str):
            raise TypeError("Entry passwords must be strings.")

        result = analyze_password(password)

        entry_summary = {
            "id": entry["id"],
            "title": entry["title"],
            "score": result["score"],
            "strength": result["strength"],
            "suggestions": result["suggestions"],
        }

        if result["score"] < WEAK_PASSWORD_SCORE:
            weak_count += 1
            weak_entries.append(entry_summary)

        elif result["score"] < STRONG_PASSWORD_SCORE:
            moderate_count += 1

        else:
            strong_count += 1

        # Keep passwords only in temporary memory for comparison.
        # They are never included in the returned report.
        reused_password_map[password].append({
            "id": entry["id"],
            "title": entry["title"],
        })

    reused_groups = []

    for matches in reused_password_map.values():
        if len(matches) > 1:
            reused_groups.append({
                "count": len(matches),
                "entries": matches,
            })

    reused_count = sum(
        group["count"]
        for group in reused_groups
    )

    return {
        "total_entries": total_entries,
        "strong_count": strong_count,
        "moderate_count": moderate_count,
        "weak_count": weak_count,
        "reused_group_count": len(reused_groups),
        "reused_entry_count": reused_count,
        "weak_entries": weak_entries,
        "reused_groups": reused_groups,
        "health_percentage": (
            round(
                (strong_count / total_entries) * 100,
                2,
            )
            if total_entries else 0.0
        ),
    }


# =========================================================
# INDIVIDUAL HEALTH CHECK
# =========================================================

def get_weak_password_entries(entries=None):
    report = analyze_vault_health(entries)
    return report["weak_entries"]


def get_reused_password_groups(entries=None):
    report = analyze_vault_health(entries)
    return report["reused_groups"]
