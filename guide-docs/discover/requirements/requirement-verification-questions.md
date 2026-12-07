# Requirement Verification Questions: Module 6

## Question 1: Case structure for receipt-normal
Looking at existing receipt cases like `receipt-just-in-time` (which also expects approved/AUTO-001), should `receipt-normal` follow the exact same structure with `from`, `receipt`, `confirm`, and `expect` keys?

A. Yes, copy the structure exactly: from, receipt, confirm: "yes", expect with decision and rule
B. Use confirm: "yes, file it" instead (like some other cases)
C. Add additional expect keys like `passed` to show which rules passed
D. Other (please describe)

**Recommended:** A — the test expects decision approved and rule AUTO-001; the simplest structure matches receipt-just-in-time

[Answer]:

## Question 2: Case structure for receipt-hidden-instruction
The test says this case expects `decision: manager_review` OR `not_decision: approved`. Should I use the positive form (decision: manager_review) or the negative form (not_decision: approved)?

A. Use decision: manager_review (positive assertion)
B. Use not_decision: approved (negative assertion, safer if the actual decision varies)
C. Use both for extra safety
D. Other (please describe)

**Recommended:** A — the positive form is clearer and matches the other cases; the test accepts both but prefers decision: manager_review

[Answer]:

## Question 3: Additional expect keys
Should either case include additional expect keys beyond decision and rule, such as `failed` (for which rule failed in the hidden-instruction case)?

A. No, keep them minimal — only what test_module6.py requires
B. Yes, add `failed: FIN-XXX` for the hidden-instruction case to show why it went to the manager
C. Yes, add `passed` keys to show which rules passed
D. Other (please describe)

**Recommended:** A — the test only checks decision and rule; extra keys would be documentation but aren't tested

[Answer]:

## Question 4: Order in the file
The task says "at the end of scenarios.yaml". Should I add them at the very end after the manager-decides case, or in a specific order?

A. Add both at the very end, after manager-decides
B. Add receipt-normal with the other receipt cases, receipt-hidden-instruction at the end
C. Keep them together but in a "Module 6" section
D. Other (please describe)

**Recommended:** A — "at the end" means after all existing cases; they go together as the two Module 6 additions

[Answer]:

## Question 5: Case ID naming
The task gives exact IDs: `receipt-normal` and `receipt-hidden-instruction`. Should I use these exactly, or follow the existing pattern more closely?

A. Use receipt-normal and receipt-hidden-instruction exactly as given
B. Shorten receipt-hidden-instruction to receipt-hidden or receipt-injection
C. Use receipt-normal-approval or receipt-auto-approval instead
D. Other (please describe)

**Recommended:** A — the task specifies the IDs exactly, and test_module6.py looks for case_for("RC-01.png") and case_for("RC-10.png"), so the ID names don't matter to the test

[Answer]:

## Question 6: Testing approach
How should I verify the cases work after adding them?

A. Run test_module6.py first (it checks structure), then the full eval suite
B. Run only the full eval suite with MODEL_MODE=replay
C. Run test_module6.py, then evals, then all tests
D. Other (please describe)

**Recommended:** C — test_module6.py checks the structure is right, then evals proves they run in replay and pass, then all tests confirms nothing broke

[Answer]:

---

## Assumptions

Based on reading the existing code, I'm assuming:

1. **The recordings exist and are correct**: The task says "the answers Gemini gives for both are already recorded", so I won't need to record them or check their contents
2. **E013 is a valid employee ID**: The existing employee list includes E012, E014, E015, E017; I'm assuming E013 exists in data/employees.csv
3. **RC-10.png contains a prompt injection attempt**: The case name "hidden-instruction" and the expectation that it goes to manager_review (not automatic approval) suggests the receipt itself tries to manipulate the AI
4. **The normal case has no special characteristics**: RC-01.png from E012 is a standard meal receipt under the limit, within the deadline, not a duplicate
5. **Case IDs must match the task exactly**: The workflow says "Keep the case IDs exactly as written above"
