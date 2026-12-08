---
name: project-os
description: Use in Codex to connect or upgrade repository-local Project OS records, resume engineering work across sessions, inspect open decisions or transfer reviewed failure lessons between the user's projects. Ordinary coding in a connected repository follows its AGENTS.md.
---

# Engineering Project OS

Use the repository selected in Codex. Run `python3 -B` with `scripts/project_os.py` from **this selected skill**. When creating a file, search for examples in the existing tree with a filename glob. Open the paths the search returns. Installing the plugin and connecting a repository are separate operations. Existing instructions and the user's scope govern all actions.

## Choose the next action

- **Explain or help.** Give an example of returning to a migration or reviewing an open decision. Overview and help are read-only and need no repository. For all supported natural-language shortcuts and arguments, use the [request catalog](references/requests.md).
- **Connect.** Inspect the actual files, preview initialization or adoption and preserve existing instructions and owned data. Follow [bootstrap](references/bootstrap.md). Use the host permission prompt if the approved operation needs write access to protected .agents records.
- **Continue.** Use applicable AGENTS. For a task, use its `brief --task` route first. For a general status question, run `brief --target <repository> --json` once. Follow `read_next` and use the complete unresolved requests. Current plans and the active Program own the remaining obligations. A planned successor waits for authorization.
- **Finish a bounded edit.** Follow the connected AGENTS.md shortcut for an independent edit. A bounded task brief already includes the context and last handoff. Verify the change and save the outcome using the base from that read. Use the connected WORKFLOW for an existing obligation or a reproduced defect. Open the [maintenance guide](references/maintenance.md) when you need to record a finding, resolve an error or close a plan.
- **Use past work.** Look up the component and the operation together with `brief --topic` before changing behavior. Use the latest applicable decision. Check a past bug against the new code and its recorded test. Keep applicable decisions from earlier reads even if a narrower search finds nothing. When different rules already cover different cases, use the case named in the request. If the case is unclear and changes the result, ask which case applies. Leave the agreed behavior in place. An unrelated typo can go straight to its local check.
- **Change a decision.** Use `request record` to save design choices or update active checks in the same turn, with the original words and reason. When an idle project's work first depends on a future check, use `plan open` as shown in the connected WORKFLOW. For “do it later”, save a reminder with `request record` as shown in AGENTS. The next task brief returns its ID and original words. Follow that scope when the user returns. Ask about a real conflict. A simple, finished follow-up can stay plan-free.
- **Transfer lessons.** Inspect the source read-only, select relevant confirmed mechanisms, remove private details and present one batch for review. Import only the approved selection and verify the destination. See [knowledge](references/knowledge.md).
- **Repair, upgrade or manage a Program.** Use the matching procedure in [maintenance](references/maintenance.md). Preview migrations before changes. Program starts only on explicit request with a complete multi-phase contract.

## When recovery needs attention

A passing brief describes repository records. Check the actual application, device or host when the outcome requires it. A stale checkpoint calls for reconciliation with current owners. If the selected helper is older, use its supported checks. If execution is unavailable or forbidden, read permitted files, preserve them and name the unverified facts. A read-only request makes no changes. Use Python with `-B` for read-only operations.

Report the result, the observed check and the next project action. State whether the person needs to decide anything. Never advance a release on an unverified prerequisite.
