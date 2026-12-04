"""Synthetic clinical laboratory reports for patient health-literacy explanation.

All patient names, dates, identifiers, and test values are 100% synthetic and
created solely for educational demonstration and evaluation.
"""

from typing import TypedDict, List


class LabItem(TypedDict):
    id: str
    test_name: str
    abbreviation: str
    value: str
    unit: str
    reference_range: str
    flag: str  # "Normal" | "High" | "Low"
    category: str
    clinical_note: str


class SyntheticLabReport(TypedDict):
    report_id: str
    title: str
    patient_alias: str
    collected_date: str
    ordering_clinician: str
    clinical_baseline_summary: str
    items: List[LabItem]


SYNTHETIC_REPORTS: List[SyntheticLabReport] = [
    {
        "report_id": "SYN-MET-001",
        "title": "Metabolic, Glycemic & Lipid Panel (Synthetic)",
        "patient_alias": "Patient A (Synthetic Demo)",
        "collected_date": "2026-11-18",
        "ordering_clinician": "Dr. Maya Patel, MD",
        "clinical_baseline_summary": (
            "Comprehensive metabolic and cardiometabolic laboratory evaluation demonstrates "
            "elevated fasting plasma glucose concentration (118 mg/dL; reference 70 - 99 mg/dL) "
            "accompanied by mildly elevated glycated hemoglobin A1c (6.1 %; reference 4.0 - 5.6 %), "
            "indicative of altered glycemic homeostasis requiring longitudinal clinical correlation. "
            "Lipid fractionation reveals hypercholesterolemia with elevated low-density lipoprotein "
            "cholesterol (148 mg/dL; reference < 100 mg/dL), borderline high-density lipoprotein "
            "cholesterol (46 mg/dL; reference >= 40 mg/dL), and elevated triglycerides (172 mg/dL; "
            "reference < 150 mg/dL). Renal filtration markers including serum creatinine (0.92 mg/dL; "
            "reference 0.60 - 1.20 mg/dL) and estimated glomerular filtration rate (96 mL/min/1.73m2; "
            "reference >= 60 mL/min/1.73m2) remain within physiological reference intervals."
        ),
        "items": [
            {
                "id": "glucose",
                "test_name": "Fasting Plasma Glucose",
                "abbreviation": "Glucose",
                "value": "118",
                "unit": "mg/dL",
                "reference_range": "70 - 99",
                "flag": "High",
                "category": "Blood Sugar",
                "clinical_note": "Elevated fasting plasma glucose concentration above physiological reference interval.",
            },
            {
                "id": "hba1c",
                "test_name": "Hemoglobin A1c",
                "abbreviation": "HbA1c",
                "value": "6.1",
                "unit": "%",
                "reference_range": "4.0 - 5.6",
                "flag": "High",
                "category": "Blood Sugar",
                "clinical_note": "Mildly elevated glycated hemoglobin reflecting 2-3 month mean glycemic exposure.",
            },
            {
                "id": "ldl",
                "test_name": "LDL Cholesterol",
                "abbreviation": "LDL-C",
                "value": "148",
                "unit": "mg/dL",
                "reference_range": "< 100",
                "flag": "High",
                "category": "Cholesterol & Lipids",
                "clinical_note": "Elevated low-density lipoprotein cholesterol concentration.",
            },
            {
                "id": "hdl",
                "test_name": "HDL Cholesterol",
                "abbreviation": "HDL-C",
                "value": "46",
                "unit": "mg/dL",
                "reference_range": ">= 40",
                "flag": "Normal",
                "category": "Cholesterol & Lipids",
                "clinical_note": "High-density lipoprotein cholesterol within acceptable protective threshold.",
            },
            {
                "id": "triglycerides",
                "test_name": "Triglycerides",
                "abbreviation": "TG",
                "value": "172",
                "unit": "mg/dL",
                "reference_range": "< 150",
                "flag": "High",
                "category": "Cholesterol & Lipids",
                "clinical_note": "Mildly elevated serum triglyceride concentration.",
            },
            {
                "id": "creatinine",
                "test_name": "Serum Creatinine",
                "abbreviation": "Cr",
                "value": "0.92",
                "unit": "mg/dL",
                "reference_range": "0.60 - 1.20",
                "flag": "Normal",
                "category": "Kidney Function",
                "clinical_note": "Serum creatinine within normal renal clearance limits.",
            },
            {
                "id": "egfr",
                "test_name": "Estimated Glomerular Filtration Rate",
                "abbreviation": "eGFR",
                "value": "96",
                "unit": "mL/min/1.73m2",
                "reference_range": ">= 60",
                "flag": "Normal",
                "category": "Kidney Function",
                "clinical_note": "Estimated glomerular filtration rate consistent with preserved filtration capacity.",
            },
        ],
    },
    {
        "report_id": "SYN-CBC-002",
        "title": "Complete Blood Count & Thyroid Panel (Synthetic)",
        "patient_alias": "Patient B (Synthetic Demo)",
        "collected_date": "2026-11-22",
        "ordering_clinician": "Dr. Jordan Chen, MD",
        "clinical_baseline_summary": (
            "Hematologic evaluation demonstrates mild normocytic reduction in hemoglobin "
            "concentration (11.2 g/dL; reference 12.0 - 15.5 g/dL) with concomitant reduction "
            "in serum ferritin (14 ng/mL; reference 15 - 150 ng/mL), whereas leukocyte count "
            "(6.4 10^3/uL; reference 4.0 - 11.0 10^3/uL) and thrombocyte count (238 10^3/uL; "
            "reference 150 - 400 10^3/uL) remain within reference boundaries. Endocrine screening "
            "shows thyroid-stimulating hormone (5.4 mIU/L; reference 0.4 - 4.0 mIU/L) above the "
            "upper reference limit with preserved free thyroxine (1.1 ng/dL; reference 0.8 - 1.8 ng/dL)."
        ),
        "items": [
            {
                "id": "hemoglobin",
                "test_name": "Hemoglobin",
                "abbreviation": "Hgb",
                "value": "11.2",
                "unit": "g/dL",
                "reference_range": "12.0 - 15.5",
                "flag": "Low",
                "category": "Red Blood Cells & Iron",
                "clinical_note": "Hemoglobin concentration mildly below standard reference interval.",
            },
            {
                "id": "ferritin",
                "test_name": "Serum Ferritin",
                "abbreviation": "Ferritin",
                "value": "14",
                "unit": "ng/mL",
                "reference_range": "15 - 150",
                "flag": "Low",
                "category": "Red Blood Cells & Iron",
                "clinical_note": "Low serum ferritin indicating diminished iron storage.",
            },
            {
                "id": "wbc",
                "test_name": "White Blood Cell Count",
                "abbreviation": "WBC",
                "value": "6.4",
                "unit": "10^3/uL",
                "reference_range": "4.0 - 11.0",
                "flag": "Normal",
                "category": "Immune & Clotting Cells",
                "clinical_note": "Leukocyte count within normal physiological distribution.",
            },
            {
                "id": "platelets",
                "test_name": "Platelet Count",
                "abbreviation": "PLT",
                "value": "238",
                "unit": "10^3/uL",
                "reference_range": "150 - 400",
                "flag": "Normal",
                "category": "Immune & Clotting Cells",
                "clinical_note": "Thrombocyte count within normal hemostatic range.",
            },
            {
                "id": "tsh",
                "test_name": "Thyroid-Stimulating Hormone",
                "abbreviation": "TSH",
                "value": "5.4",
                "unit": "mIU/L",
                "reference_range": "0.4 - 4.0",
                "flag": "High",
                "category": "Thyroid Function",
                "clinical_note": "Elevated pituitary thyrotropin above upper reference limit.",
            },
            {
                "id": "ft4",
                "test_name": "Free Thyroxine",
                "abbreviation": "Free T4",
                "value": "1.1",
                "unit": "ng/dL",
                "reference_range": "0.8 - 1.8",
                "flag": "Normal",
                "category": "Thyroid Function",
                "clinical_note": "Free thyroxine concentration within euthyroid reference limits.",
            },
        ],
    },
    {
        "report_id": "SYN-LFT-003",
        "title": "Electrolytes & Liver Enzyme Panel (Synthetic)",
        "patient_alias": "Patient C (Synthetic Demo)",
        "collected_date": "2026-11-29",
        "ordering_clinician": "Dr. Elena Alvarez, MD",
        "clinical_baseline_summary": (
            "Serum electrolyte profiling confirms normonatremia (139 mEq/L; reference 135 - 145 mEq/L) "
            "and normokalemia (4.2 mEq/L; reference 3.5 - 5.1 mEq/L). Hepatic aminotransferase panel "
            "reveals mild transaminase elevation in alanine aminotransferase (58 U/L; reference 7 - 45 U/L) "
            "with normal aspartate aminotransferase (34 U/L; reference 8 - 40 U/L) and total bilirubin "
            "(0.7 mg/dL; reference 0.1 - 1.2 mg/dL), necessitating follow-up assessment by the ordering provider."
        ),
        "items": [
            {
                "id": "sodium",
                "test_name": "Serum Sodium",
                "abbreviation": "Na",
                "value": "139",
                "unit": "mEq/L",
                "reference_range": "135 - 145",
                "flag": "Normal",
                "category": "Electrolytes",
                "clinical_note": "Sodium concentration within normal homeostatic limits.",
            },
            {
                "id": "potassium",
                "test_name": "Serum Potassium",
                "abbreviation": "K",
                "value": "4.2",
                "unit": "mEq/L",
                "reference_range": "3.5 - 5.1",
                "flag": "Normal",
                "category": "Electrolytes",
                "clinical_note": "Potassium concentration within normal reference limits.",
            },
            {
                "id": "alt",
                "test_name": "Alanine Aminotransferase",
                "abbreviation": "ALT",
                "value": "58",
                "unit": "U/L",
                "reference_range": "7 - 45",
                "flag": "High",
                "category": "Liver Enzymes",
                "clinical_note": "Mildly elevated hepatic transaminase level.",
            },
            {
                "id": "ast",
                "test_name": "Aspartate Aminotransferase",
                "abbreviation": "AST",
                "value": "34",
                "unit": "U/L",
                "reference_range": "8 - 40",
                "flag": "Normal",
                "category": "Liver Enzymes",
                "clinical_note": "Aspartate aminotransferase within reference range.",
            },
            {
                "id": "bilirubin",
                "test_name": "Total Bilirubin",
                "abbreviation": "TBIL",
                "value": "0.7",
                "unit": "mg/dL",
                "reference_range": "0.1 - 1.2",
                "flag": "Normal",
                "category": "Liver Enzymes",
                "clinical_note": "Total bilirubin within normal hepatic clearance range.",
            },
        ],
    },
]


def get_report_by_id(report_id: str) -> SyntheticLabReport:
    for report in SYNTHETIC_REPORTS:
        if report["report_id"] == report_id:
            return report
    raise KeyError(f"Unknown synthetic report_id: {report_id}")
