# PlainLab — Patient Lab Literacy & Clinician Review Tool

A zero-dependency Python + web prototype that explains **synthetic** laboratory reports at three selectable reading levels while keeping every numeric value, unit, and reference range verbatim, avoiding diagnostic or treatment advice, and enforcing a clinician approval gate before sharing.

## Features
- **Three Selectable Reading Levels**:
  - **Level 1 (`basic`)**: Short everyday sentences targeting Grade 5 or below.
  - **Level 2 (`intermediate`)**: Plain-language explanations with simple body-system context (Grades 6–8).
  - **Level 3 (`standard`)**: Detailed plain-clinical overview (Grades 9–12).
- **Exact Value & Unit Preservation**: Verifies verbatim preservation of every lab value, unit, and reference range (`verifier.py`).
- **Clinical Safety Guardrails**: Blocks diagnostic claims and treatment/medication advice (`verifier.py`).
- **Clinician Review & Approval Gate**: Locks patient sharing (`/api/share/...`) until a clinician explicitly approves the text (`workflow.py`). Editing text automatically resets approval to `pending_review`.
- **Readability Grade Reduction Metrics**: Computes Flesch-Kincaid Grade Level and Reading Ease against the clinical narrative baseline (`readability.py`).

## Running the App

```powershell
C:\Users\EXOTI\AppData\Local\Programs\Python\Python311\python.exe server.py
```

Then open `http://127.0.0.1:8050` in your browser.

## Running Tests

```powershell
C:\Users\EXOTI\AppData\Local\Programs\Python\Python311\python.exe -m unittest discover -s tests -v
```
