"""Verification engine for exact lab value/unit preservation and clinical safety guardrails."""

import re
from typing import Dict, List, Tuple
from synthetic_reports import SyntheticLabReport


# Guardrail patterns forbidding diagnosis or treatment/medication advice.
# Negative lookbehind/context phrasing is avoided where overly broad; instead we match
# positive diagnostic or prescriptive assertions.
_SAFETY_RULES: List[Tuple[str, str, re.Pattern]] = [
    (
        "diagnosis_claim",
        "Avoid diagnostic claims (e.g., stating the patient has a condition).",
        re.compile(
            r"\b(?:this means you have|you are diagnosed with|confirms that you have|"
            r"you suffer from|indicates you have|definitive diagnosis|is diagnostic of|"
            r"you have (?:diabetes|prediabetes|anemia|hypothyroidism|hyperthyroidism|"
            r"heart disease|kidney disease|liver disease|hypertension|a disease|an illness|a condition)|"
            r"you are (?:diabetic|anemic|hypothyroid|hyperthyroid))\b",
            re.IGNORECASE,
        ),
    ),
    (
        "treatment_advice",
        "Avoid treatment, medication, or dosing recommendations.",
        re.compile(
            r"\b(?:you should take|start taking|stop taking|take \d+|increase your dose|"
            r"decrease your dose|change your dose|prescribe|prescription for|"
            r"recommended treatment|treatment plan is|begin therapy|start medication|"
            r"stop your medication|dosage of)\b",
            re.IGNORECASE,
        ),
    ),
]


def verify_value_preservation(report: SyntheticLabReport, text: str) -> Dict[str, object]:
    """Verify every lab value, unit, and reference range is preserved verbatim."""
    per_item = []
    preserved_count = 0

    for item in report["items"]:
        exact_value_unit = f"{item['value']} {item['unit']}"
        exact_range = item["reference_range"]

        value_unit_present = bool(
            re.search(
                rf"(?<![0-9A-Za-z.]){re.escape(item['value'])}\s+{re.escape(item['unit'])}(?![0-9A-Za-z])",
                text,
            )
        )
        range_present = exact_range in text
        item_ok = value_unit_present and range_present

        if item_ok:
            preserved_count += 1

        per_item.append(
            {
                "id": item["id"],
                "test_name": item["test_name"],
                "expected_value_unit": exact_value_unit,
                "expected_reference_range": exact_range,
                "value_unit_preserved": value_unit_present,
                "reference_range_preserved": range_present,
                "preserved": item_ok,
            }
        )

    total = len(report["items"])
    rate = round((preserved_count / total) * 100.0, 2) if total else 100.0
    return {
        "all_preserved": preserved_count == total,
        "preserved_count": preserved_count,
        "total_count": total,
        "preservation_rate": rate,
        "items": per_item,
    }


def check_clinical_safety(text: str) -> Dict[str, object]:
    """Scan explanation text for forbidden diagnostic or treatment language."""
    violations = []
    for rule_id, guidance, pattern in _SAFETY_RULES:
        for match in pattern.finditer(text):
            violations.append(
                {
                    "rule_id": rule_id,
                    "matched_phrase": match.group(0),
                    "guidance": guidance,
                }
            )

    return {
        "passed": len(violations) == 0,
        "violation_count": len(violations),
        "violations": violations,
    }


def evaluate_text(report: SyntheticLabReport, text: str) -> Dict[str, object]:
    """Run both preservation verification and clinical safety checks."""
    preservation = verify_value_preservation(report, text)
    safety = check_clinical_safety(text)
    return {
        "preservation": preservation,
        "safety": safety,
        "eligible_for_approval": bool(preservation["all_preserved"] and safety["passed"]),
    }
