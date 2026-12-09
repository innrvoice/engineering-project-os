# Changelog

Project OS started as a way to leave engineering work in the repository so the next chat could pick it up. These entries describe what changed for someone using it. Dates refer to GitHub releases unless the entry names the Directory.

## 3.0.1

A finished plan can use a file that a future upgrade needs to edit. For example, you might have used `AGENTS.md` to show which rule you agreed on. The upgrade now saves the exact copy the plan approved before updating the working file. The preview shows where that copy will go. Your plan stays closed and you can check its original evidence afterward.

## 3.0.0

You can change your mind before anyone writes the code. Codex can save your original words, link the new decision to the one it replaced and look it up when a later chat touches the same part of the app. In one comparison, we changed the order of two settings after first asking to remove one of them. A fresh chat with 3.0 made the revised change on both screens. [What the next chat built and what it cost](EFFICIENCY.md)

Small jobs can fit around a larger one. You can fix a typo while a release waits for a phone check. The next chat sees both the edit and the check you still owe. If another chat has changed the plan in the meantime, Codex reads that decision before saving. You can also ask it to leave something for after the release.

3.0 runs in Codex. The separate ChatGPT workflow ends with 2.3.0. You can upgrade a project from 2.2.3, 2.2.4 or 2.3.0 in the folder you already use. When the release information is the only change to the inputs of a current progress note, the upgrade preserves its wording and the identity of any plan it closed. If the note was already out of date, you keep the original so Codex can see what changed. [Upgrade an existing project](docs/SETUP.md#upgrade-to-301)

## [2.3.0] - 2026-11-03

Starting a new chat became simpler. The read-only `brief` command brings together the current plan, open requests, blockers and the next files to read. It checks whether the saved handoff still matches those records. An active Program remains visible even between plans. When files are handed to ChatGPT, the transfer workflow checks that hidden records and the full checkpoint survived the round trip.

## [2.2.4] - 2026-10-16

A fix can outlive the file originally used to prove it. This release preserves the exact evidence bytes and their provenance when an upgrade must replace the original file. Later sessions can distinguish a result checked at the time from a check rerun today. The release process also requires code and security review of the exact commit offered to users.

## [2.2.3] - 2026-10-16

Codex can give a reproduced bug a stable ID, record its evidence and update the same finding after a repair. The saved handoff can detect changed project records, and closing a plan writes the new checkpoint together with the completion decision. This release documented version-pinned installation through the GitHub marketplace and standalone skill.

## [2.2.2] - Directory publication confirmed 2026-10-16

When you ask to reuse lessons, Codex can start from bugs it recorded during everyday work. It removes private details and shows you the proposed lessons together. You choose which ones to add to the new project.

## [2.2.1] - Directory publication reported 2026-10-01

Ask whether a task can finish and see `READY` or `NOT_READY` with its outstanding conditions. Codex checks new requests and cancellations as it records them, so another chat can recover what you actually asked for. The GitHub release followed on October 4.

## [2.2.0] - Directory publication reported 2026-09-30

Changing your mind became part of the project record. Codex keeps original requests, routes a compatible change into the current plan, holds a conflict for clarification and leaves a separate task for later. A plan can close only when its own requirements have evidence. Older projects keep their history when moving to the new records.

## [2.1.1] - 2026-09-15

The guides clarified how to work in each host. Codex works directly in the repository. ChatGPT can help with the project material you give it. The update improved discovery and starter requests while preserving the existing project format.

## [2.1.0] - 2026-09-15

You can take a useful lesson from one project to another. Codex prepares a portable copy for review and checks that it fits the destination. You choose what to share. Importing the same lesson twice skips the duplicate, and conflicting versions require a decision.

## [2.0.5] - 2026-09-15

You can ask what Project OS does before giving it a repository. The walkthrough starts with a concrete case of returning to unfinished work and explains how a confirmed failure can become a lesson you choose to reuse.

## [2.0.4] - 2026-09-14

The GitHub release brought together the two preceding Directory updates. Clearer starter prompts let you begin with a project description, ask for a setup proposal or supply files for an inspection. The guides explain how to update an installation and how much project material each task needs.

## 2.0.3 - 2026-09-14 - Universal Plugin Directory only

The Directory became the main installation route. The plugin could be discovered when selected in ChatGPT, and the guides explained what files to supply before asking for an assessment of an existing project.

## 2.0.2 - 2026-09-14 - Universal Plugin Directory only

The Directory package enabled the skill in both ChatGPT and Codex. Shared starter prompts made sense in either host.

## [2.0.1] - 2026-09-14

Updates gained protection against concurrent edits, redirected writes and accidental downgrades. The release also introduced a reproducible ZIP with its own documentation and review examples, plus public privacy and support information.

## [2.0.0] - 2026-09-13

One permanent Standard setup replaced the installation profiles. When a job needs several phases, you can open a temporary Program and archive its contract when finished. Natural-language requests became the normal way to operate Project OS. Existing projects gained a single conflict-checked upgrade with rollback on failure.

## [1.0.1] - 2026-09-13

The setup guide explained how to install the standalone skill from GitHub, connect it to a repository and use it day to day. The checker began detecting mismatched release versions in managed project files.

## [1.0.0] - 2026-09-13

The first release put plans, context, findings and lessons in ordinary repository files. You could initialize a fresh project or adopt existing project records while preserving owned files. Optional guidance covered services, web, mobile, data and delivery work.

[1.0.0]: https://github.com/innrvoice/engineering-project-os/releases/tag/v1.0.0
[1.0.1]: https://github.com/innrvoice/engineering-project-os/compare/v1.0.0...v1.0.1
[2.0.0]: https://github.com/innrvoice/engineering-project-os/compare/v1.0.1...v2.0.0
[2.0.1]: https://github.com/innrvoice/engineering-project-os/compare/v2.0.0...v2.0.1
[2.0.4]: https://github.com/innrvoice/engineering-project-os/compare/v2.0.1...v2.0.4
[2.0.5]: https://github.com/innrvoice/engineering-project-os/compare/v2.0.4...v2.0.5
[2.1.0]: https://github.com/innrvoice/engineering-project-os/compare/v2.0.5...v2.1.0
[2.1.1]: https://github.com/innrvoice/engineering-project-os/compare/v2.1.0...v2.1.1
[2.2.0]: https://github.com/innrvoice/engineering-project-os/commit/751cfe03e2b1fc03d2a2c793586dbe4a686ce4c4
[2.2.1]: https://github.com/innrvoice/engineering-project-os/releases/tag/v2.2.1
[2.2.2]: https://github.com/innrvoice/engineering-project-os/commit/c7fd7f660d60cb418406dcd94ba704168d334fde
[2.2.3]: https://github.com/innrvoice/engineering-project-os/releases/tag/v2.2.3
[2.2.4]: https://github.com/innrvoice/engineering-project-os/releases/tag/v2.2.4
[2.3.0]: https://github.com/innrvoice/engineering-project-os/releases/tag/v2.3.0
