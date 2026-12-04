"""Clinician review and approval workflow gating patient sharing."""

from datetime import datetime, timezone
from typing import Dict, Tuple
from synthetic_reports import SYNTHETIC_REPORTS, get_report_by_id
from explainer import READING_LEVELS, generate_explanation
from readability import compare_readability, compute_readability
from verifier import evaluate_text


class ReviewStateStore:
    """In-memory review state per (report_id, reading_level)."""

    def __init__(self) -> None:
        self._records: Dict[Tuple[str, str], Dict[str, object]] = {}
        self.reset_all()

    def reset_all(self) -> None:
        self._records.clear()
        for report in SYNTHETIC_REPORTS:
            for level in READING_LEVELS:
                self._init_record(report["report_id"], level)

    def _init_record(self, report_id: str, level: str) -> Dict[str, object]:
        report = get_report_by_id(report_id)
        draft_text = generate_explanation(report, level)
        record = self._build_record(
            report_id=report_id,
            level=level,
            text=draft_text,
            status="pending_review",
            reviewer="",
            review_notes="",
            reviewed_at=None,
        )
        self._records[(report_id, level)] = record
        return record

    def _build_record(
        self,
        report_id: str,
        level: str,
        text: str,
        status: str,
        reviewer: str,
        review_notes: str,
        reviewed_at: str | None,
    ) -> Dict[str, object]:
        report = get_report_by_id(report_id)
        evaluation = evaluate_text(report, text)
        readability = compute_readability(text)
        comparison = compare_readability(report["clinical_baseline_summary"], text)

        # Even if previously approved, enforce strict gate if text fails checks.
        effective_status = status
        if status == "approved" and not evaluation["eligible_for_approval"]:
            effective_status = "pending_review"

        return {
            "report_id": report_id,
            "level": level,
            "level_meta": READING_LEVELS[level],
            "text": text,
            "status": effective_status,
            "share_unlocked": effective_status == "approved",
            "reviewer": reviewer,
            "review_notes": review_notes,
            "reviewed_at": reviewed_at,
            "readability": readability,
            "comparison": comparison,
            "evaluation": evaluation,
        }

    def get_record(self, report_id: str, level: str) -> Dict[str, object]:
        if level not in READING_LEVELS:
            raise ValueError(f"Invalid reading level: {level}")
        key = (report_id, level)
        if key not in self._records:
            return self._init_record(report_id, level)
        return self._records[key]

    def update_draft(self, report_id: str, level: str, new_text: str) -> Dict[str, object]:
        """Edit draft text; automatically resets approval so edited text must be re-reviewed."""
        self.get_record(report_id, level)
        record = self._build_record(
            report_id=report_id,
            level=level,
            text=new_text,
            status="pending_review",
            reviewer="",
            review_notes="Text modified; awaiting clinician re-review.",
            reviewed_at=None,
        )
        self._records[(report_id, level)] = record
        return record

    def reset_draft(self, report_id: str, level: str) -> Dict[str, object]:
        """Regenerate system draft and reset status to pending_review."""
        return self._init_record(report_id, level)

    def submit_review(
        self,
        report_id: str,
        level: str,
        decision: str,
        reviewer: str,
        review_notes: str = "",
        edited_text: str | None = None,
    ) -> Dict[str, object]:
        """Process clinician approval or revision request."""
        if decision not in ("approved", "changes_requested"):
            raise ValueError("Decision must be 'approved' or 'changes_requested'.")
        reviewer_clean = reviewer.strip()
        if not reviewer_clean:
            raise ValueError("Clinician reviewer name/credentials are required.")

        current = self.get_record(report_id, level)
        text_to_check = edited_text if edited_text is not None else str(current["text"])
        report = get_report_by_id(report_id)
        evaluation = evaluate_text(report, text_to_check)

        if decision == "approved" and not evaluation["eligible_for_approval"]:
            raise ValueError(
                "Cannot approve: text failed exact value/unit preservation or clinical safety checks."
            )

        timestamp = datetime.now(timezone.utc).isoformat()
        record = self._build_record(
            report_id=report_id,
            level=level,
            text=text_to_check,
            status=decision,
            reviewer=reviewer_clean,
            review_notes=review_notes.strip(),
            reviewed_at=timestamp,
        )
        self._records[(report_id, level)] = record
        return record

    def get_all_levels_summary(self, report_id: str) -> Dict[str, object]:
        report = get_report_by_id(report_id)
        baseline_readability = compute_readability(report["clinical_baseline_summary"])
        levels = {}
        for level in READING_LEVELS:
            levels[level] = self.get_record(report_id, level)
        return {
            "report": report,
            "baseline_readability": baseline_readability,
            "levels": levels,
        }
