# Group 6 Final Project — Revision Plan and Completion Checklist

This plan responds directly to the instructor's 51/100 feedback and the DSA4153 final-project requirements. It is aligned to the original Group 6 presentation, `docs/Presentation_Slides.pdf`, which defines the title, three research questions, PSA table coverage, existing figures, and limitations. The original raw and cleaned PSA tables and existing eight visualizations have been retained.

## Phase 1 — Python programming
- [x] Preserve modular `src/` architecture.
- [x] Add a reusable NumPy vectorized year-over-year calculation with zero-denominator handling.
- [x] Add an efficiency comparison between vectorized pandas aggregation and a Python-loop baseline; verify equal outputs before reporting timing.
- [x] Add docstrings to the principal workflow functions and new modules.
- [ ] Conduct a final team code review and document each member's review.

## Phase 2 — Data acquisition, cleaning, integration, validation
- [x] Preserve original raw source snapshots and existing cleaning outputs.
- [x] Integrate the two sources at the shared `Region-Year` grain over 2020–2023: aggregate the four practitioner categories within each region-year, pivot hospital ownership into government/private columns, normalize equivalent region labels, then join on `Region + Year`.
- [x] Validate one-to-one Region-Year join cardinality, matched/unmatched keys, and row counts (the supplied data produce 68 matched Region-Year keys).
- [x] Preserve unlike measures and units as separate columns; do not imply practitioner and hospital counts are interchangeable.
- [x] Add a data dictionary and data provenance/access-date register.
- [ ] Replace source-link verification placeholders with the exact official PSA landing/download URLs and original access dates used by the team.

## Phase 3 — Testing, error handling, reproducibility
- [x] Expand automated tests for missing files, malformed numerical input, zero denominators, integration coverage, efficiency correctness, visualization outputs, and full workflow.
- [x] Add persistent workflow logging in `logs/workflow.log`.
- [x] Pin dependencies and state Python version.
- [x] Record a real defect and verified correction in `docs/DEFECT_LOG.md`.
- [x] Save a test-result snapshot in `outputs/reports/test_results.txt`.
- [ ] A second group member must reproduce the workflow from a fresh environment and complete `docs/PEER_REPRODUCTION_RECORD.md`.

## Phase 4 — Analysis and visualization
- [x] Add an executed Jupyter notebook linking questions, source modules, outputs, figures, and interpretation.
- [x] Export the notebook as HTML.
- [x] Retain the eight existing figures and produce annual NumPy change metrics.

## Phase 5 — Documentation and collaboration
- [x] Add an updated README, data dictionary, revised technical report PDF, the group's original presentation PDF, presentation-context note, and this revision plan.
- [x] Add contribution/review and individual-statement templates.
- [ ] Team members must confirm actual work, review evidence, individual statements, and assistance disclosure before submission.
- [ ] Add the real repository URL and final commit hash; these cannot be inferred from the supplied ZIP.

## Phase 6 — Final verification
- [x] Execute `python main.py` successfully.
- [x] Execute the automated test suite successfully (8 tests passed in the packaging environment).
- [ ] Run the documented fresh-environment reproduction on another member's computer.
- [ ] Verify official source URLs, original access dates, instructor repository access, and group-specific contribution details.

## Important completion boundary
The program and generated artifacts have been revised to reflect the group's presentation and tested in this environment. The presentation's three analytical questions remain the project's research questions; the Region-Year join is a technical integration step, not a substituted research question. Items requiring information or actions only the student group can truthfully provide (repository URL/commit, original download dates, member review evidence, fresh-machine reproduction, and individual statements) are explicitly left for the group to complete. Do not submit those placeholders as completed evidence.
