# ADR 001: Side effects need user confirmation

Status: accepted, 2026-12-24

Context: The agent can create inspection requests. A wrong meter ID or date, or an instruction hidden in a document, could cause a wrong action.

Decision: `answer()` never runs `create_inspection_request`. It returns a proposed action, and `execute_action()` runs it only after the user presses Confirm. Only tools listed in `SIDE_EFFECTS` can be executed this way.

Consequences: Mistakes can be caught before anything happens, at the cost of one extra click. Every new tool with side effects must be added to `SIDE_EFFECTS`, and we must test that it is not run without confirmation.
