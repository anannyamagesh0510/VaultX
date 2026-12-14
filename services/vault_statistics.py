
from collections import Counter

from services.vault_service import get_all_password_entries
from services.vault_health_service import analyze_vault_health


# =========================================================
# VAULT OVERVIEW
# =========================================================

def get_vault_statistics():
    entries = get_all_password_entries()

    total_entries = len(entries)

    category_counts = Counter(
        entry["category"]
        for entry in entries
    )

    category_distribution = [
        {
            "category": category,
            "count": count,
        }
        for category, count in sorted(
            category_counts.items(),
            key=lambda item: item[0].casefold(),
        )
    ]

    health_report = analyze_vault_health(entries)

    return {
        "total_entries": total_entries,
        "total_categories": len(category_counts),
        "category_distribution": category_distribution,
        "strong_passwords": health_report["strong_count"],
        "moderate_passwords": health_report["moderate_count"],
        "weak_passwords": health_report["weak_count"],
        "reused_password_groups": health_report["reused_group_count"],
        "health_percentage": health_report["health_percentage"],
    }


# =========================================================
# CATEGORY STATISTICS
# =========================================================

def get_category_statistics():
    statistics = get_vault_statistics()

    return statistics["category_distribution"]


# =========================================================
# SECURITY SUMMARY
# =========================================================

def get_security_summary():
    statistics = get_vault_statistics()

    return {
        "health_percentage": statistics["health_percentage"],
        "strong_passwords": statistics["strong_passwords"],
        "moderate_passwords": statistics["moderate_passwords"],
        "weak_passwords": statistics["weak_passwords"],
        "reused_password_groups": statistics["reused_password_groups"],
        "total_entries": statistics["total_entries"],
    }
