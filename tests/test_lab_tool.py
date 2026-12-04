"""Unit, workflow, and HTTP API tests for the PlainLab Lab Literacy Tool."""

import json
import os
import sys
import threading
import unittest
import urllib.error
import urllib.request
from http.server import ThreadingHTTPServer

PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

from explainer import READING_LEVELS, generate_explanation
from readability import compare_readability, compute_readability
from server import create_handler
from synthetic_reports import SYNTHETIC_REPORTS
from verifier import check_clinical_safety, verify_value_preservation
from workflow import ReviewStateStore


class LabLiteracyCoreTests(unittest.TestCase):
    def test_all_reports_preserve_values_and_pass_safety_at_all_levels(self) -> None:
        for report in SYNTHETIC_REPORTS:
            for level in READING_LEVELS:
                text = generate_explanation(report, level)
                preservation = verify_value_preservation(report, text)
                safety = check_clinical_safety(text)

                self.assertTrue(
                    preservation["all_preserved"],
                    f"{report['report_id']} ({level}) failed preservation: {preservation}",
                )
                self.assertEqual(preservation["preservation_rate"], 100.0)
                self.assertTrue(
                    safety["passed"],
                    f"{report['report_id']} ({level}) failed safety: {safety}",
                )

    def test_readability_grade_reduction_across_all_levels(self) -> None:
        for report in SYNTHETIC_REPORTS:
            baseline = compute_readability(report["clinical_baseline_summary"])
            basic_cmp = compare_readability(
                report["clinical_baseline_summary"],
                generate_explanation(report, "basic"),
            )
            inter_cmp = compare_readability(
                report["clinical_baseline_summary"],
                generate_explanation(report, "intermediate"),
            )
            std_cmp = compare_readability(
                report["clinical_baseline_summary"],
                generate_explanation(report, "standard"),
            )

            self.assertGreater(baseline["flesch_kincaid_grade"], 10.0)
            self.assertGreater(basic_cmp["grade_reduction"], 4.0)
            self.assertGreater(inter_cmp["grade_reduction"], 2.0)
            self.assertGreater(std_cmp["grade_reduction"], 0.0)
            self.assertLessEqual(
                basic_cmp["adapted_grade"],
                inter_cmp["adapted_grade"],
            )
            self.assertLessEqual(
                inter_cmp["adapted_grade"],
                std_cmp["adapted_grade"],
            )

    def test_safety_guardrail_blocks_diagnosis_and_treatment(self) -> None:
        diag_text = "Your HbA1c is 6.1 %, which means you have diabetes."
        tx_text = "You should take 500 mg of metformin daily as your treatment plan is set."

        diag_res = check_clinical_safety(diag_text)
        tx_res = check_clinical_safety(tx_text)

        self.assertFalse(diag_res["passed"])
        self.assertGreaterEqual(diag_res["violation_count"], 1)
        self.assertFalse(tx_res["passed"])
        self.assertGreaterEqual(tx_res["violation_count"], 1)

    def test_value_preservation_detects_altered_value_or_unit(self) -> None:
        report = SYNTHETIC_REPORTS[0]
        text = generate_explanation(report, "basic").replace("118 mg/dL", "120 mg/dL")
        preservation = verify_value_preservation(report, text)
        self.assertFalse(preservation["all_preserved"])
        self.assertLess(preservation["preservation_rate"], 100.0)

    def test_clinician_approval_gate_and_edit_invalidation(self) -> None:
        store = ReviewStateStore()
        report_id = "SYN-MET-001"

        initial = store.get_record(report_id, "basic")
        self.assertEqual(initial["status"], "pending_review")
        self.assertFalse(initial["share_unlocked"])

        # Cannot approve unsafe text.
        unsafe_text = initial["text"] + "\nYou have diabetes and should take 500 mg daily."
        with self.assertRaises(ValueError):
            store.submit_review(
                report_id=report_id,
                level="basic",
                decision="approved",
                reviewer="Dr. Maya Patel, MD",
                edited_text=unsafe_text,
            )

        # Valid approval unlocks sharing.
        approved = store.submit_review(
            report_id=report_id,
            level="basic",
            decision="approved",
            reviewer="Dr. Maya Patel, MD",
            review_notes="Checked all numbers.",
        )
        self.assertEqual(approved["status"], "approved")
        self.assertTrue(approved["share_unlocked"])

        # Editing approved text resets status back to pending_review and re-locks sharing.
        edited = store.update_draft(report_id, "basic", approved["text"] + "\nExtra note.")
        self.assertEqual(edited["status"], "pending_review")
        self.assertFalse(edited["share_unlocked"])


class LabLiteracyApiTests(unittest.TestCase):
    def setUp(self) -> None:
        self.store = ReviewStateStore()
        self.server = ThreadingHTTPServer(("127.0.0.1", 0), create_handler(self.store))
        self.port = self.server.server_address[1]
        self.thread = threading.Thread(target=self.server.serve_forever, daemon=True)
        self.thread.start()
        self.base_url = f"http://127.0.0.1:{self.port}"
        self.opener = urllib.request.build_opener(urllib.request.ProxyHandler({}))

    def tearDown(self) -> None:
        self.server.shutdown()
        self.server.server_close()

    def _get(self, path: str):
        with self.opener.open(self.base_url + path) as resp:
            return resp.status, json.loads(resp.read().decode("utf-8"))

    def _post(self, path: str, payload: dict):
        req = urllib.request.Request(
            self.base_url + path,
            data=json.dumps(payload).encode("utf-8"),
            headers={"Content-Type": "application/json"},
            method="POST",
        )
        with self.opener.open(req) as resp:
            return resp.status, json.loads(resp.read().decode("utf-8"))

    def test_end_to_end_share_gate_api(self) -> None:
        status, reports_data = self._get("/api/reports")
        self.assertEqual(status, 200)
        self.assertEqual(len(reports_data["reports"]), 3)

        # Before approval, /api/share returns 403.
        with self.assertRaises(urllib.error.HTTPError) as ctx:
            self.opener.open(self.base_url + "/api/share/SYN-CBC-002/intermediate")
        self.assertEqual(ctx.exception.code, 403)
        ctx.exception.close()

        # Approve intermediate level.
        status, rev_data = self._post(
            "/api/review",
            {
                "report_id": "SYN-CBC-002",
                "level": "intermediate",
                "decision": "approved",
                "reviewer": "Dr. Jordan Chen, MD",
                "review_notes": "Approved for patient portal.",
            },
        )
        self.assertEqual(status, 200)
        self.assertTrue(rev_data["record"]["share_unlocked"])

        # After approval, /api/share returns 200.
        status, share_data = self._get("/api/share/SYN-CBC-002/intermediate")
        self.assertEqual(status, 200)
        self.assertEqual(share_data["approved_by"], "Dr. Jordan Chen, MD")
        self.assertTrue(share_data["preservation"]["all_preserved"])


if __name__ == "__main__":
    unittest.main()
