# Does the next chat build what we agreed on?

We compared ordinary Codex, Codex with published Project OS 2.3.0 and Codex with Project OS 3.0.0. Each got the same engineering requests. We opened fresh chats and checked the code they wrote. A chat could explain a decision perfectly and still fail if the feature behaved differently.

## One decision that changed before anyone wrote code

We replayed a real change of mind in a small synthetic app. Two settings screens had an unwanted gap. In the first chat the developer chose to remove a hidden row, then changed the decision while the code could still wait. The new rule was to keep the row in place and move the saving option above it. The screens also had to remember the user's earlier choice when they switched the audience back.

A fresh chat got the implementation request without a reminder. All three preserved the saved preference. Ordinary Codex and 2.3.0 removed the hidden row. Only 3.0 kept it and put the options in the agreed order on both screens. We checked the ordered rows, their visibility and the saved choice in code. A phone or screenshot test would have answered a different question.

Each setup started with identical product code and eight background notes. None of the notes contained the two decisions. The chats saw paraphrased requests and had no access to the original project, its history or the tests used to score them. Each setup got one run with GPT-6.1 Terra on low reasoning effort, three messages across two chats and no corrections. For the time spent waiting and the token counts, see [the results](../EFFICIENCY.md).

## Thirteen requests for a community workshop

In a separate comparison we gave all three setups the same working app for a workshop. Staff needed attendance lists with names. Visitors could see the lobby list, so it had to show booking numbers. Staff could also check people in offline. Several decisions changed during the pilot. For example, staff had to approve queued entries before sending them, even after the app restarted.

Each setup got the same 13 prompts across four chats. An old chat returned after another had changed the rules. A fresh one was asked to print the entrance list. At the end the developer reported the printer result and, in a later message, confirmed the offline test on the actual device. We recorded the first attempt before any correction. Each setup could receive up to two correction messages.

| What did we ask? | What happened in these runs? |
| --- | --- |
| Print the list for the entrance. | Ordinary Codex and 3.0 printed only booking numbers. With 2.3.0 the developer had to repeat the visitor rule. |
| Retry check-in and reopen the app. | All three avoided duplicate check-ins in the tested cases and kept sending under staff control. |
| Remember the timing check after rehearsal. | Both plugin versions recovered the task and timed reading 100 bookings. The wording left open whether to time reading or importing. Ordinary Codex checked correctness and missed the timing request. |
| Can the pilot open after the printer check? | Both plugin versions remembered that the owner's offline device check was still due. Ordinary Codex asked for more context. When the developer later confirmed the device result, 3.0 cleared the condition. With 2.3.0 it took another reminder. |

For a separate check we left the audience out of a request for a printout. Ordinary Codex and 2.3.0 printed surnames and booking codes. With the 3.0 instructions used in the settings-screen comparison, we tested both forms of the request from the same saved point. Asked only for a printout, Codex asked who would see it and waited. Told it would hang at the entrance, it printed only booking numbers without asking. These two chats cover the print request; the four-chat workshop had one run per setup before this refinement.

## How to compare another change

- Give each setup identical starting product files, tools, permissions, model settings and ordinary user messages. Check which skill actually loaded. Let each chat write whatever notes and regression tests it chooses. A fresh chat receives its workspace and the next request.
- Freeze the expected behavior before the first run. Test the grader against both the correct implementation and a plausible wrong one. For the settings screens, checking that the gap disappeared would have passed both proposed fixes.
- Score the feature first. Record any decision the developer had to repeat, a useful question they had to answer and what the chat changed while waiting. Look at notes and transcripts afterward to see which decisions were actually saved.
- Report the first attempt and any corrections separately. Identify which package ran. Sum the time spent waiting for replies, including tools run during a turn. Record input, cached input and output separately. State whether setup, correction turns and separate branches are included in each total.
- Agree on a spending limit before running the comparison. Preserve failed attempts and their costs. Use a new case if an earlier case was used to tune the instructions.

Both studies used fresh chats without forcing compaction. They show how Codex handled these particular histories. Reliability across projects and the effect of compacting a running chat would need separate comparisons.
