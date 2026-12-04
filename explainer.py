"""Three-tier patient explanation generator for synthetic laboratory reports.

Strictly preserves every lab value, unit, and reference range verbatim while
excluding any diagnostic claims or treatment recommendations.
"""

from typing import Dict, List
from synthetic_reports import LabItem, SyntheticLabReport


READING_LEVELS = {
    "basic": {
        "id": "basic",
        "label": "Level 1: Basic",
        "target_grade": "Grade 5 or below",
        "audience": "Short sentences and everyday words for easy reading.",
    },
    "intermediate": {
        "id": "intermediate",
        "label": "Level 2: Intermediate",
        "target_grade": "Grades 6 - 8",
        "audience": "Clear plain language with simple body-system context.",
    },
    "standard": {
        "id": "standard",
        "label": "Level 3: Standard",
        "target_grade": "Grades 9 - 12",
        "audience": "Detailed plain-clinical overview explaining biomarker roles.",
    },
}


# Per-biomarker educational descriptions (strictly non-diagnostic, no treatment advice).
_TEST_KNOWLEDGE: Dict[str, Dict[str, str]] = {
    "glucose": {
        "basic_what": "This test checks the sugar in your blood after not eating overnight.",
        "intermediate_what": "Fasting blood glucose measures the amount of sugar in your blood after an overnight fast.",
        "standard_what": "Fasting plasma glucose measures circulating blood glucose following an overnight fast to reflect baseline carbohydrate regulation.",
    },
    "hba1c": {
        "basic_what": "This test shows your average blood sugar over the past 2 to 3 months.",
        "intermediate_what": "Hemoglobin A1c tracks how much sugar has attached to your red blood cells over the last 2 to 3 months.",
        "standard_what": "Hemoglobin A1c quantifies the proportion of glycated hemoglobin, serving as an indicator of average glycemic levels across roughly 8 to 12 weeks.",
    },
    "ldl": {
        "basic_what": "This test checks a fat in your blood often called LDL.",
        "intermediate_what": "LDL cholesterol is a blood fat that can build up inside blood vessel walls over time.",
        "standard_what": "Low-density lipoprotein cholesterol transports lipids through the bloodstream and is evaluated as part of routine cardiovascular risk profiling.",
    },
    "hdl": {
        "basic_what": "This test checks a helpful fat in your blood called HDL.",
        "intermediate_what": "HDL cholesterol helps carry extra fats away from your blood vessels to your liver.",
        "standard_what": "High-density lipoprotein cholesterol participates in reverse cholesterol transport from peripheral tissues back to the liver.",
    },
    "triglycerides": {
        "basic_what": "This test checks another type of fat in your blood.",
        "intermediate_what": "Triglycerides are blood fats that store extra energy from the foods you eat.",
        "standard_what": "Serum triglycerides represent circulating lipid esters used for energy storage and metabolic transport.",
    },
    "creatinine": {
        "basic_what": "This test checks a body waste item that healthy kidneys clean out.",
        "intermediate_what": "Creatinine is a natural muscle waste product that your kidneys filter out of your blood.",
        "standard_what": "Serum creatinine is a muscular metabolic byproduct cleared primarily by renal glomerular filtration, offering a standard marker of kidney filtration.",
    },
    "egfr": {
        "basic_what": "This number shows how well your kidneys clean your blood.",
        "intermediate_what": "eGFR estimates how fast your kidneys filter waste from your blood each minute.",
        "standard_what": "Estimated glomerular filtration rate approximates the volume of plasma filtered by the renal glomeruli per minute.",
    },
    "hemoglobin": {
        "basic_what": "This test checks the part of your red blood cells that carries air to your body.",
        "intermediate_what": "Hemoglobin is the iron-rich protein in red blood cells that carries oxygen from your lungs.",
        "standard_what": "Hemoglobin is the oxygen-transport metalloprotein within erythrocytes responsible for systemic oxygen delivery.",
    },
    "ferritin": {
        "basic_what": "This test shows how much iron your body has saved up.",
        "intermediate_what": "Ferritin is a protein that stores iron inside your cells for your body to use later.",
        "standard_what": "Serum ferritin reflects intracellular iron storage reserves available for erythropoiesis and cellular metabolism.",
    },
    "wbc": {
        "basic_what": "This test counts the blood cells that help fight germs.",
        "intermediate_what": "White blood cells are immune cells that help protect your body from germs and illness.",
        "standard_what": "The leukocyte count enumerates circulating white blood cells involved in innate and adaptive immune defense.",
    },
    "platelets": {
        "basic_what": "This test counts tiny blood parts that help stop bleeding.",
        "intermediate_what": "Platelets are small cell pieces that clump together to help your blood clot after a cut.",
        "standard_what": "Thrombocyte count measures circulating platelets essential for primary hemostasis and vascular clot formation.",
    },
    "tsh": {
        "basic_what": "This test checks a signal from your brain that tells your neck gland how fast to work.",
        "intermediate_what": "TSH is a messenger hormone from the brain that tells your thyroid gland how active to be.",
        "standard_what": "Thyroid-stimulating hormone is a pituitary glycoprotein that regulates thyroid hormone synthesis and metabolic signaling.",
    },
    "ft4": {
        "basic_what": "This test checks a hormone from your neck gland that helps set your body speed.",
        "intermediate_what": "Free T4 measures the active thyroid hormone in your blood that helps control body energy.",
        "standard_what": "Free thyroxine measures the unbound circulating fraction of T4 available for cellular metabolic regulation.",
    },
    "sodium": {
        "basic_what": "This test checks salt in your blood to see your fluid balance.",
        "intermediate_what": "Sodium is a blood salt that helps keep water balanced inside and outside your cells.",
        "standard_what": "Serum sodium is the primary extracellular electrolyte governing plasma osmolality and fluid distribution.",
    },
    "potassium": {
        "basic_what": "This test checks a mineral that helps your heart and muscles work smoothly.",
        "intermediate_what": "Potassium is an important blood mineral that supports normal nerve signals and muscle movement.",
        "standard_what": "Serum potassium is a critical intracellular-extracellular electrolyte required for cardiac and neuromuscular membrane potential.",
    },
    "alt": {
        "basic_what": "This test checks a liver protein that can rise when the liver works hard.",
        "intermediate_what": "ALT is a protein mostly found in liver cells that helps show how your liver is doing.",
        "standard_what": "Alanine aminotransferase is a predominantly hepatic cytosolic enzyme evaluated as an indicator of hepatocellular integrity.",
    },
    "ast": {
        "basic_what": "This test checks another protein found in your liver and muscles.",
        "intermediate_what": "AST is an enzyme found in the liver, heart, and muscles that helps check tissue health.",
        "standard_what": "Aspartate aminotransferase is an intracellular transaminase distributed across hepatic and muscular tissues.",
    },
    "bilirubin": {
        "basic_what": "This test checks a yellow waste item that your liver clears out.",
        "intermediate_what": "Bilirubin is a yellow substance made when old red blood cells break down and your liver clears it.",
        "standard_what": "Total bilirubin measures circulating heme breakdown pigment processed and excreted through hepatic conjugation.",
    },
}


def _flag_phrase(flag: str, level: str) -> str:
    normalized = flag.strip().lower()
    if level == "basic":
        if normalized == "high":
            return "above the usual range"
        if normalized == "low":
            return "below the usual range"
        return "inside the usual range"
    if level == "intermediate":
        if normalized == "high":
            return "above the reference range"
        if normalized == "low":
            return "below the reference range"
        return "within the reference range"
    if normalized == "high":
        return "elevated above the standard reference interval"
    if normalized == "low":
        return "lower than the standard reference interval"
    return "within the expected reference interval"


def _item_explanation(item: LabItem, level: str) -> str:
    """Build a single-item explanation preserving exact value, unit, and range."""
    knowledge = _TEST_KNOWLEDGE.get(item["id"], {})
    exact_result = f"{item['value']} {item['unit']}"
    exact_range = item["reference_range"]
    comparison = _flag_phrase(item["flag"], level)

    if level == "basic":
        what = knowledge.get(
            "basic_what",
            f"This test checks {item['test_name']} in your blood.",
        )
        return (
            f"{item['test_name']} ({item['abbreviation']}): "
            f"Your value is {exact_result}. "
            f"The usual range is {exact_range} {item['unit']}. "
            f"Your result is {comparison}. "
            f"{what}"
        )

    if level == "intermediate":
        what = knowledge.get(
            "intermediate_what",
            f"{item['test_name']} measures a key marker in your blood.",
        )
        return (
            f"{item['test_name']} ({item['abbreviation']}): "
            f"Your result is {exact_result}, compared with a reference range of {exact_range} {item['unit']}. "
            f"This number is {comparison}. "
            f"{what}"
        )

    what = knowledge.get(
        "standard_what",
        f"{item['test_name']} quantifies a laboratory biomarker relevant to general physiological evaluation.",
    )
    return (
        f"{item['test_name']} ({item['abbreviation']}): "
        f"Measured value is {exact_result} (reference interval: {exact_range} {item['unit']}), "
        f"which is {comparison}. "
        f"{what}"
    )


def generate_explanation(report: SyntheticLabReport, level: str) -> str:
    """Generate a full patient-facing explanation for a report at the chosen reading level."""
    if level not in READING_LEVELS:
        raise ValueError(f"Unsupported reading level: {level}")

    out_of_range = [item for item in report["items"] if item["flag"].lower() != "normal"]
    in_range = [item for item in report["items"] if item["flag"].lower() == "normal"]

    lines: List[str] = []

    if level == "basic":
        lines.append(f"Lab Summary for {report['patient_alias']} ({report['collected_date']}).")
        lines.append(
            f"This report shows {len(report['items'])} lab checks. "
            f"{len(in_range)} checks are inside the usual range, and {len(out_of_range)} checks are outside it."
        )
        lines.append("")
        for item in report["items"]:
            lines.append(_item_explanation(item, "basic"))
        lines.append("")
        lines.append(
            "What to know: These notes explain what each test checks. "
            "They do not name an illness or suggest any medicine. "
            f"Please talk with {report['ordering_clinician']} about what these numbers mean for you."
        )
    elif level == "intermediate":
        lines.append(f"Patient Lab Guide: {report['title']} ({report['collected_date']}).")
        lines.append(
            f"Out of {len(report['items'])} tests in this panel, {len(in_range)} fall within the reference range "
            f"and {len(out_of_range)} fall outside the reference range."
        )
        lines.append("")
        for item in report["items"]:
            lines.append(_item_explanation(item, "intermediate"))
        lines.append("")
        lines.append(
            "Important note: This summary explains your lab measurements in plain language. "
            "It does not provide a medical diagnosis or suggest any treatment. "
            f"Please review these results with {report['ordering_clinician']}."
        )
    else:
        lines.append(f"Structured Laboratory Explanation: {report['title']} ({report['collected_date']}).")
        lines.append(
            f"This panel includes {len(report['items'])} analytes, with {len(in_range)} values within "
            f"reference limits and {len(out_of_range)} values outside standard reference intervals."
        )
        lines.append("")
        for item in report["items"]:
            lines.append(_item_explanation(item, "standard"))
        lines.append("")
        lines.append(
            "Clinical boundary notice: These educational descriptions explain individual biomarker functions "
            "while keeping every numeric value and unit unchanged. They do not establish a diagnosis or recommend "
            f"treatment. Discuss clinical interpretation with {report['ordering_clinician']}."
        )

    return "\n".join(lines)
