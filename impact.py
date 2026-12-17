"""Measures defined for this lab. Inputs are two independent offline evaluations."""


def measures(data, rows):
    selected = next((r for r in rows if r["subject"] == "Threshold 5"), None)
    if selected is None:
        raise ValueError("Include threshold 5 in both inputs for this comparison")
    metrics = selected["metrics"]
    return {
        "Missed cases at threshold 5": len(metrics["missed"]),
        "False alerts at threshold 5": len(metrics["false_positives"]),
        "Recall at threshold 5": f'{metrics["recall"]:.1%}',
    }


def validate_pair(before, after):
    if before["cases"] != after["cases"]:
        raise ValueError("Compare the same labeled cases and events")


GUIDANCE = (
    "Compare the same labeled cases at threshold five. Check misses and false alerts "
    "together before selecting a window."
)
