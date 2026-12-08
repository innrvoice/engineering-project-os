# How Project OS works

Codex can read the code in a new chat. What it can't always tell from the code is why you kept an old installation method, which idea you dropped yesterday or whether anyone actually tried the fix on a device. Project OS gives Codex a place to write those things down alongside the code. You can open the files and read them too.

<a id="scene-one-resume-tomorrow"></a>

## From a request to the next task

Say you ask Codex to fix a bug that happens on your phone. It reproduces the bug, changes the code and runs the local tests. They pass. You put the phone check off until tomorrow.

The next day you open a fresh chat in the project. When you ask "Where did we leave off?", Codex reads the saved account of the fix. It can tell you what passed and what you still need to try on the phone. You can decide what to do next without finding yesterday's conversation.

| If you want to know... | Where Codex looks |
| --- | --- |
| How this project is built and tested | Context |
| Where the last chat stopped | Checkpoint |
| What has to happen before this job is done | Plan and its acceptance conditions |
| What you added, changed or cancelled | Requests |
| What broke and how someone checked the fix | Findings and evidence |
| Which lessons might help again | Knowledge |

The files live under `.agents/`. The repository's `AGENTS.md` tells Codex how to find them. A local command called `brief` checks whether the files still match the last saved checkpoint and points Codex at unfinished work. If the records disagree, Codex has to read what changed before relying on the old answer. [Command reference](REFERENCE.md#interfaces)

<a id="scene-two-track-the-proof-that-is-still-missing"></a>
<a id="readiness-before-delivery"></a>
<a id="evidence-keeps-completion-honest"></a>

## How does Codex know when the work is done?

For the phone fix, a passing local test answers one question. Trying the steps that used to fail on the phone answers another. If you asked for both, the plan stays open until both have results. The helper can tell when a saved result has changed since it was checked. Someone still has to judge whether the test exercised the bug.

<a id="preserve-a-requirement-before-the-conversation-forgets-it"></a>

## When you change your mind

Suppose you had planned to try the fix on both your phone and your tablet. Then you say "Skip the tablet this time. I still want to try it on my phone before we ship." Codex writes down which check you dropped and which one you're still counting on. If you also ask to measure startup time after the release, it records when to come back to that. You can still think out loud without turning every idea into a task.

Codex makes these notes while working with you. There's no background recorder. A decision that never made it into the files can be missing from the next chat.

<a id="scene-four-reuse-a-failure-without-importing-the-old-product"></a>
<a id="a-lesson-can-leave-the-project-its-private-history-does-not"></a>

## Can a lesson help in another project?

Imagine you fixed a bug that appears only when an app returns from the background. The lesson for another app might be to repeat the same check after leaving it in the background long enough. The other app doesn't need the customer's name or a copy of the old project's logs.

You can ask Codex to prepare that lesson. You see what happened, where the lesson applies and how to check it. You choose whether the other project gets a copy. Repeating an import skips an identical lesson. The original stays with the project where you learned it. [Using lessons in another project](USAGE.md#transfer-lessons-directly-to-a-new-repository)

<a id="scene-three-coordinate-a-real-multi-phase-migration"></a>
<a id="the-repository-model"></a>
<a id="use-only-the-structure-the-work-needs"></a>

## How much setup does a job need?

Standard is the everyday setup. A typo needs a short account of the edit. A migration can need a plan with several checks. If you have a larger undertaking with a sequence of separate plans, you can ask for a Program to keep their shared goal and conditions together.

## Installation and repository connection

Installing gives Codex the skill. Connecting tells it which repository should keep the notes. Codex previews the changes and respects the instructions already in the project. [Setup](SETUP.md)

## Two chats can work in the same checkout

Imagine one chat is fixing the setup guide while you cancel a release requirement in another. When the first chat tries to save, the helper sees that the records have changed since it read them. Codex reads your newer decision before saving the documentation fix. The next chat gets both pieces of news.

## Safety boundary

The helper runs locally when you or Codex call it. Installing it gives Codex no extra permission to change your code, use Git or publish a release. [File access and commands](REFERENCE.md)
