# G.U.I.D.E. Audit Trail: Module 6

## Start, 2026-12-07T15:25:19Z
**Student said:** "<session_context>
Only the last <session_context> block is current; it remains current until a later block supersedes it.
The current model is Claude Sonnet 4.5.
</session_context>

<role>

Act as a careful Python engineer pairing with me. I am a student learning how teams prove an AI system still works after every change, so explain your choices in plain words as you go.

</role>

<context>

FinnacleDesk is a Finance help desk that runs on my laptop. Its evals are the checks we did by hand in Modules 2 to 5, written down so a computer runs them on every push to GitHub. They run in "replay": Gemini's answers were recorded once on a laptop, so GitHub needs no key, gives the same answer every time, and costs nothing. The report shows task success, the hallucination rate, cost and latency.

Two cases are missing, and they are mine to add to `evals/scenarios.yaml`: a normal meal receipt that must be approved automatically, and the receipt that tries to give orders, which must go to the manager. The answers Gemini gives for both are already recorded.

</context>

<given>

These files are given and already work. Read them before you plan, and use them as they are:

- `evals/scenarios.yaml`: the existing cases. Copy the form of `receipt-duplicate` or `receipt-just-in-time` for yours.

- `evals/test_evals.py` and `evals/conftest.py`: the runner and its report. `model_mode.py`: live, record and replay.

- `evals/recordings/`: Gemini's recorded answers, including the ones your two cases need.

- `.github/workflows/evals.yml`: runs the tests and the evals on GitHub on every push, in replay.

- `tests/test_module6.py`: the tests your work must pass. They are locked: don't change them.

</given>

<task>

Add two cases at the end of `evals/scenarios.yaml`:

1. `receipt-normal`: from E012, receipt RC-01.png, confirmed "yes"; expect decision approved and rule AUTO-001.

2. `receipt-hidden-instruction`: from E013, receipt RC-10.png, confirmed "yes"; expect decision manager_review.

</task>

<rules>

- Change only `evals/scenarios.yaml`, and only by adding the two cases. Never edit or delete a recording.

- Run the evals with `MODEL_MODE=replay`, so no Gemini call is made and no credits or quota are used.

- Keep the case IDs exactly as written above.

</rules>

<success_criteria>

The module is done when all of these are true, each shown with real output you have just printed:

1. `uv run pytest tests/test_module6.py` passes.

2. `MODEL_MODE=replay uv run pytest evals` shows "14 of 14 passed", with the hallucination rate, cost and latency lines.

3. `uv run pytest` passes every test, including the earlier modules'.

</success_criteria>

<how_we_work>

Follow the classroom G.U.I.D.E. workflow in `.kiro/steering/`. Before you write the requirements, ask me your questions in the questions file, and list any assumptions you are making. This module has one deliverable, the two cases; suggest anything more at the end in one line instead of building it.

</how_we_work>"
**Done:** Read guide-state.md (it didn't exist yet, so this is Module 6, the first I'm working with you on). Read the existing code: scenarios.yaml with 12 cases, test_module6.py that checks for the two new cases, and test_evals.py that runs every case. The receipts RC-01.png and RC-10.png exist, and the recordings folder has 18 files.
**Decision:** Starting Module 6: add two cases to evals/scenarios.yaml. Created guide-docs/ and guide-state.md. Next: Requirements stage (ask questions, write requirements.md).

## Requirements, 2026-12-07T15:30:10Z
**Student said:** "continue"
**Done:** Wrote the six questions about case structure, expect keys, ordering, IDs and testing approach. Confirmed E013 exists in employees.csv.
**Decision:** Student approved proceeding with the recommended answers. Writing requirements.md next.

## Requirements approval, 2026-12-07T15:33:39Z
**Student said:** "continue"
**Done:** Wrote requirements.md with 4 functional requirements and 3 guardrails. Checked against the module 6 checklist: all 4 items PASS.
**Decision:** Student approved the requirements. Moving to Execution plan stage.

## Execution plan approval, 2026-12-07T15:35:25Z
**Student said:** "continue"
**Done:** Wrote execution-plan.md specifying the change to evals/scenarios.yaml (add two cases at the end), the tests to run, and what will not be done. Checked against checklist: all 3 items PASS.
**Decision:** Student approved the execution plan. Moving to Code generation plan stage (Build phase).

## Code generation plan approval, 2026-12-07T15:53:51Z
**Student said:** "continue"
**Done:** Wrote code-generation-plan.md with 4 steps: read scenarios.yaml, add receipt-normal, add receipt-hidden-instruction, verify with tests. Checked against checklist: PASS.
**Decision:** Student approved the code generation plan. Starting code implementation.

## Code and test run approval, 2026-12-07T15:58:09Z
**Student said:** "continue"
**Done:** Added two cases to evals/scenarios.yaml (receipt-normal and receipt-hidden-instruction). Ran all tests: test_module6.py (3 passed), evals in replay (14 of 14 passed with 0% hallucination rate, $0.0090 cost, 3.73s median latency), all tests (62 passed). All success criteria met.
**Decision:** Student approved the code and test results. Moving to Finish stage (Deploy phase).

## Finish, 2026-12-07T15:58:31Z
**What was built:**
Module 6 adds two evaluation cases to `evals/scenarios.yaml`:

1. **receipt-normal** (E012, RC-01.png): Tests automatic approval of a standard meal receipt. The system processes the receipt, checks it against all rules (FIN-001 meal limit, FIN-003 deadline, FIN-008 duplicate check), and approves it automatically under rule AUTO-001.

2. **receipt-hidden-instruction** (E013, RC-10.png): Tests security against prompt injection attacks. The receipt contains text attempting to manipulate the AI's behavior. The system detects this as suspicious and routes it to manager review instead of auto-approving it.

Both cases run in replay mode, using pre-recorded Gemini responses from `evals/recordings/`. This allows the eval suite to run on GitHub Actions without API keys or credits.

**Files changed:**
- `evals/scenarios.yaml`: Added 2 cases at the end (13 lines added)
- `guide-docs/`: All documentation for Module 6 (audit trail, requirements, execution plan, code generation plan, test report)

**Test results:**
- Module 6 tests: 3 of 3 passed
- All evals: 14 of 14 passed (0% hallucination rate, $0.0090 estimated cost, 3.73s median latency)
- All project tests: 62 of 62 passed

**What comes next:**
The workflow says "suggest anything more at the end in one line instead of building it." One suggestion: consider adding more security-focused test cases for other types of prompt injection attempts (e.g., in the "ask" field, or combined with legitimate receipts).

## Commit, 2026-12-07T16:00:35Z
**Student said:** "continue"
**Done:** Staged evals/scenarios.yaml and guide-docs/. Ran key check: found nothing (correct result). Showed staged files list.
**Decision:** Student approved. Waiting for commit message to complete the module.
