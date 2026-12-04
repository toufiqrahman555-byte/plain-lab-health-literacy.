const state = {
  reports: [],
  currentReportId: null,
  currentLevel: "basic",
  bundle: null,
  editTimer: null,
};

const els = {
  reportSelect: document.getElementById("reportSelect"),
  levelCards: document.querySelectorAll(".level-card"),
  kpiGradeReduction: document.getElementById("kpiGradeReduction"),
  kpiGradeDetail: document.getElementById("kpiGradeDetail"),
  kpiPreservation: document.getElementById("kpiPreservation"),
  kpiPreservationDetail: document.getElementById("kpiPreservationDetail"),
  kpiSafety: document.getElementById("kpiSafety"),
  kpiSafetyDetail: document.getElementById("kpiSafetyDetail"),
  kpiShareGate: document.getElementById("kpiShareGate"),
  kpiShareDetail: document.getElementById("kpiShareDetail"),
  reportTitle: document.getElementById("reportTitle"),
  reportMeta: document.getElementById("reportMeta"),
  labTableBody: document.getElementById("labTableBody"),
  baselineGradeBadge: document.getElementById("baselineGradeBadge"),
  baselineSummary: document.getElementById("baselineSummary"),
  gradeBars: document.getElementById("gradeBars"),
  tabReviewBtn: document.getElementById("tabReviewBtn"),
  tabPatientBtn: document.getElementById("tabPatientBtn"),
  reviewPane: document.getElementById("reviewPane"),
  patientPane: document.getElementById("patientPane"),
  draftTextarea: document.getElementById("draftTextarea"),
  resetDraftBtn: document.getElementById("resetDraftBtn"),
  safetyAlerts: document.getElementById("safetyAlerts"),
  reviewerInput: document.getElementById("reviewerInput"),
  notesInput: document.getElementById("notesInput"),
  approveBtn: document.getElementById("approveBtn"),
  changesBtn: document.getElementById("changesBtn"),
  reviewFeedback: document.getElementById("reviewFeedback"),
  lockedState: document.getElementById("lockedState"),
  unlockedState: document.getElementById("unlockedState"),
  approvedBanner: document.getElementById("approvedBanner"),
  patientHandout: document.getElementById("patientHandout"),
  copyHandoutBtn: document.getElementById("copyHandoutBtn"),
  downloadJsonBtn: document.getElementById("downloadJsonBtn"),
  copyConfirm: document.getElementById("copyConfirm"),
};

async function apiGet(url) {
  const res = await fetch(url);
  const data = await res.json();
  if (!res.ok) throw new Error(data.error || "Request failed");
  return data;
}

async function apiPost(url, payload) {
  const res = await fetch(url, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(payload),
  });
  const data = await res.json();
  if (!res.ok) throw new Error(data.error || "Request failed");
  return data;
}

function statusLabel(status) {
  if (status === "approved") return "Approved";
  if (status === "changes_requested") return "Changes Requested";
  return "Pending Review";
}

function renderLevelPills() {
  if (!state.bundle) return;
  for (const level of ["basic", "intermediate", "standard"]) {
    const rec = state.bundle.levels[level];
    const pill = document.getElementById(`pill-${level}`);
    pill.textContent = statusLabel(rec.status);
    pill.className = `status-pill ${rec.status}`;
  }
  els.levelCards.forEach((btn) => {
    btn.classList.toggle("active", btn.dataset.level === state.currentLevel);
  });
}

function renderKPIs(record) {
  const comp = record.comparison;
  const pres = record.evaluation.preservation;
  const safety = record.evaluation.safety;

  els.kpiGradeReduction.textContent =
    comp.grade_reduction >= 0
      ? `-${comp.grade_reduction} grades`
      : `+${Math.abs(comp.grade_reduction)} grades`;
  els.kpiGradeReduction.className = `kpi-value ${comp.grade_reduction > 0 ? "ok" : "warn"}`;
  els.kpiGradeDetail.textContent =
    `Baseline ${comp.baseline_grade} -> Level ${comp.adapted_grade} (Ease +${comp.ease_gain})`;

  els.kpiPreservation.textContent = `${pres.preserved_count} / ${pres.total_count} (${pres.preservation_rate}%)`;
  els.kpiPreservation.className = `kpi-value ${pres.all_preserved ? "ok" : "bad"}`;
  els.kpiPreservationDetail.textContent = pres.all_preserved
    ? "All values, units, and ranges preserved verbatim"
    : "Missing or altered lab value/unit detected";

  els.kpiSafety.textContent = safety.passed
    ? "Passed"
    : `${safety.violation_count} Violation(s)`;
  els.kpiSafety.className = `kpi-value ${safety.passed ? "ok" : "bad"}`;
  els.kpiSafetyDetail.textContent = safety.passed
    ? "No diagnostic or treatment advice detected"
    : "Blocked phrase found in explanation text";

  els.kpiShareGate.textContent = record.share_unlocked ? "Unlocked" : "Locked";
  els.kpiShareGate.className = `kpi-value ${record.share_unlocked ? "ok" : "warn"}`;
  els.kpiShareDetail.textContent = record.share_unlocked
    ? `Approved by ${record.reviewer}`
    : "Awaiting clinician approval";
}

function renderLabTable(report, record) {
  els.reportTitle.textContent = report.title;
  els.reportMeta.textContent = `${report.report_id} • ${report.patient_alias} • Collected ${report.collected_date} • ${report.ordering_clinician}`;
  els.baselineSummary.textContent = report.clinical_baseline_summary;
  els.baselineGradeBadge.textContent = `FK Grade ${state.bundle.baseline_readability.flesch_kincaid_grade}`;

  const auditMap = {};
  for (const item of record.evaluation.preservation.items) {
    auditMap[item.id] = item;
  }

  els.labTableBody.innerHTML = "";
  for (const item of report.items) {
    const audit = auditMap[item.id];
    const flagClass =
      item.flag.toLowerCase() === "high"
        ? "badge-high"
        : item.flag.toLowerCase() === "low"
        ? "badge-low"
        : "badge-normal";
    const auditBadge = audit && audit.preserved
      ? `<span class="badge badge-normal">Exact</span>`
      : `<span class="badge badge-fail">Missing</span>`;

    const tr = document.createElement("tr");
    tr.innerHTML = `
      <td><strong>${item.test_name}</strong><br><span class="muted">${item.category}</span></td>
      <td class="mono">${item.value} ${item.unit}</td>
      <td class="mono">${item.reference_range} ${item.unit}</td>
      <td><span class="badge ${flagClass}">${item.flag}</span></td>
      <td>${auditBadge}</td>
    `;
    els.labTableBody.appendChild(tr);
  }
}

function renderGradeBars() {
  const baseGrade = state.bundle.baseline_readability.flesch_kincaid_grade;
  const rows = [
    { label: "Clinical Baseline", grade: baseGrade, baseline: true },
    { label: "Level 3: Standard", grade: state.bundle.levels.standard.readability.flesch_kincaid_grade },
    { label: "Level 2: Intermediate", grade: state.bundle.levels.intermediate.readability.flesch_kincaid_grade },
    { label: "Level 1: Basic", grade: state.bundle.levels.basic.readability.flesch_kincaid_grade },
  ];
  const maxGrade = Math.max(16, ...rows.map((r) => r.grade));

  els.gradeBars.innerHTML = "";
  for (const row of rows) {
    const pct = Math.min(100, Math.round((row.grade / maxGrade) * 100));
    const div = document.createElement("div");
    div.className = "bar-row";
    div.innerHTML = `
      <span>${row.label}</span>
      <div class="bar-track"><div class="bar-fill ${row.baseline ? "baseline" : ""}" style="width:${pct}%"></div></div>
      <span class="mono">Gr ${row.grade}</span>
    `;
    els.gradeBars.appendChild(div);
  }
}

function renderAlertsAndApproval(record) {
  const issues = [];
  if (!record.evaluation.preservation.all_preserved) {
    const missing = record.evaluation.preservation.items
      .filter((i) => !i.preserved)
      .map((i) => `${i.test_name} (${i.expected_value_unit}, range ${i.expected_reference_range})`);
    issues.push(`Missing exact value/unit/range for: ${missing.join("; ")}`);
  }
  if (!record.evaluation.safety.passed) {
    for (const v of record.evaluation.safety.violations) {
      issues.push(`Safety guardrail (${v.rule_id}): "${v.matched_phrase}" — ${v.guidance}`);
    }
  }

  if (issues.length > 0) {
    els.safetyAlerts.classList.remove("hidden");
    els.safetyAlerts.innerHTML = issues.map((msg) => `<div>• ${msg}</div>`).join("");
  } else {
    els.safetyAlerts.classList.add("hidden");
    els.safetyAlerts.innerHTML = "";
  }

  els.approveBtn.disabled = !record.evaluation.eligible_for_approval;
}

function renderPatientSharePane(record) {
  if (!record.share_unlocked) {
    els.lockedState.classList.remove("hidden");
    els.unlockedState.classList.add("hidden");
    return;
  }
  els.lockedState.classList.add("hidden");
  els.unlockedState.classList.remove("hidden");
  els.approvedBanner.textContent =
    `Approved for patient sharing by ${record.reviewer} (${new Date(record.reviewed_at).toLocaleString()})` +
    (record.review_notes ? ` — Note: ${record.review_notes}` : "");
  els.patientHandout.textContent = record.text;
}

function renderAll(syncTextarea = true) {
  if (!state.bundle) return;
  const record = state.bundle.levels[state.currentLevel];

  renderLevelPills();
  renderKPIs(record);
  renderLabTable(state.bundle.report, record);
  renderGradeBars();
  renderAlertsAndApproval(record);
  renderPatientSharePane(record);

  if (syncTextarea) {
    els.draftTextarea.value = record.text;
    els.reviewerInput.value = record.reviewer || state.bundle.report.ordering_clinician;
    els.notesInput.value = record.review_notes || "";
  }
}

async function loadReport(reportId) {
  state.currentReportId = reportId;
  state.bundle = await apiGet(`/api/reports/${encodeURIComponent(reportId)}`);
  els.reviewFeedback.textContent = "";
  renderAll(true);
}

async function pushDraftUpdate(text) {
  const res = await apiPost("/api/draft/update", {
    report_id: state.currentReportId,
    level: state.currentLevel,
    text,
  });
  state.bundle.levels[state.currentLevel] = res.record;
  renderAll(false);
}

async function init() {
  const data = await apiGet("/api/reports");
  state.reports = data.reports;
  els.reportSelect.innerHTML = "";
  for (const r of state.reports) {
    const opt = document.createElement("option");
    opt.value = r.report_id;
    opt.textContent = `${r.report_id} — ${r.title}`;
    els.reportSelect.appendChild(opt);
  }
  if (state.reports.length > 0) {
    await loadReport(state.reports[0].report_id);
  }
}

els.reportSelect.addEventListener("change", (e) => {
  loadReport(e.target.value);
});

els.levelCards.forEach((btn) => {
  btn.addEventListener("click", () => {
    state.currentLevel = btn.dataset.level;
    els.reviewFeedback.textContent = "";
    renderAll(true);
  });
});

els.tabReviewBtn.addEventListener("click", () => {
  els.tabReviewBtn.classList.add("active");
  els.tabPatientBtn.classList.remove("active");
  els.reviewPane.classList.remove("hidden");
  els.patientPane.classList.add("hidden");
});

els.tabPatientBtn.addEventListener("click", () => {
  els.tabPatientBtn.classList.add("active");
  els.tabReviewBtn.classList.remove("active");
  els.patientPane.classList.remove("hidden");
  els.reviewPane.classList.add("hidden");
});

els.draftTextarea.addEventListener("input", () => {
  clearTimeout(state.editTimer);
  state.editTimer = setTimeout(() => {
    pushDraftUpdate(els.draftTextarea.value).catch((err) => {
      els.reviewFeedback.textContent = err.message;
    });
  }, 220);
});

els.resetDraftBtn.addEventListener("click", async () => {
  const res = await apiPost("/api/draft/reset", {
    report_id: state.currentReportId,
    level: state.currentLevel,
  });
  state.bundle.levels[state.currentLevel] = res.record;
  els.reviewFeedback.textContent = "System draft restored. Clinician approval reset to Pending Review.";
  renderAll(true);
});

async function handleReview(decision) {
  try {
    const res = await apiPost("/api/review", {
      report_id: state.currentReportId,
      level: state.currentLevel,
      decision,
      reviewer: els.reviewerInput.value,
      review_notes: els.notesInput.value,
      text: els.draftTextarea.value,
    });
    state.bundle.levels[state.currentLevel] = res.record;
    els.reviewFeedback.textContent =
      decision === "approved"
        ? "Approved! Patient Share View is now unlocked for this reading level."
        : "Marked as Changes Requested. Patient sharing remains locked.";
    renderAll(true);
  } catch (err) {
    els.reviewFeedback.textContent = `Error: ${err.message}`;
  }
}

els.approveBtn.addEventListener("click", () => handleReview("approved"));
els.changesBtn.addEventListener("click", () => handleReview("changes_requested"));

els.copyHandoutBtn.addEventListener("click", async () => {
  const record = state.bundle.levels[state.currentLevel];
  await navigator.clipboard.writeText(record.text);
  els.copyConfirm.textContent = "Copied to clipboard.";
  setTimeout(() => (els.copyConfirm.textContent = ""), 2500);
});

els.downloadJsonBtn.addEventListener("click", async () => {
  const shared = await apiGet(`/api/share/${state.currentReportId}/${state.currentLevel}`);
  const blob = new Blob([JSON.stringify(shared, null, 2)], { type: "application/json" });
  const url = URL.createObjectURL(blob);
  const a = document.createElement("a");
  a.href = url;
  a.download = `${state.currentReportId}-${state.currentLevel}-approved.json`;
  a.click();
  URL.revokeObjectURL(url);
});

init().catch((err) => {
  console.error(err);
  els.reviewFeedback.textContent = `Initialization error: ${err.message}`;
});
