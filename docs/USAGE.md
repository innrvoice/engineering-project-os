# Usage

Once your project is connected, talk to Codex the way you usually do. You can say "fix the crash" or "where did we leave off?" Use `$project-os` when you want to work on the setup itself or bring lessons over from another project. [Connect a repository](SETUP.md#connect-a-repository)

## Work on a normal engineering task

~~~text
Fix the crash when the input is missing and run the focused tests.
~~~

Codex tries to make the crash happen, fixes what it can reproduce and runs the relevant tests. It saves a note about what broke and how it checked the fix. If you're still the only person who can try it on the phone, that stays on the list. You don't need a separate plan for every bug.

## Use a decision in a later change

Say you tell Codex, "Keep avatars in memory until logout can clear the disk cache." Later you ask a fresh chat to speed up avatars. It can look up the decision and check what logout does before changing where the images are stored.

If you later approve disk storage, a search for the original rule can lead Codex to the decision that replaced it. If you only said "maybe we could store them on disk", the original rule still applies. Codex can work within it or ask you about disk storage if the requested change depends on it.

## Return to work in a new Codex task

Open the repository and ask:

~~~text
Where did we leave off?
~~~

Codex checks the notes in your repository. For the crash above, it might tell you "The local tests passed. You still need to try the fix on your phone." If another chat changed the plan, Codex checks that decision before telling you what's next.

Maybe you had also asked to try the fix on a tablet. In a second chat you say "Skip the tablet this time. I still want to check my phone." When you go back to the first chat, Codex reads the newer decision. You can carry on with the phone check without having the same conversation twice.

The new chat can read what was saved in the project. If a decision stayed only in the old conversation, you may still have to remind it. If you've asked for a read-only check, Codex can explain a disagreement between the notes and the files without changing either.

## Add a requirement during work

~~~text
Also handle reconnecting after the app has been offline. Keep the existing retry behavior.
~~~

Codex keeps your wording, including "keep the existing retry behavior". It records what needs to change and how it will check that both requirements hold. If you add a separate idea for after this job, Codex can leave it for later. If two requests disagree, it keeps both and asks which one you mean. When you cancel something, the next chat can see what you dropped and why.

<a id="see-what-prevents-closure"></a>

## Find out whether you can ship

~~~text
$project-os Tell me what is complete, what remains and whether this outcome can be closed.
~~~

Codex can tell you what passed, what still needs checking and whose turn it is. If you agreed to test the fix on your phone before shipping, passing the local tests answers only part of the question. The plan stays open. The same goes for a change that still needs to be tried on a remote server. If all you asked for was a source change, the agreed checks can finish that job.

The helper checks whether the results you asked for are on file. Someone still needs to run the right test. A tidy set of records alone can't tell you whether the crash is gone from your phone.

<a id="everyday-findings-and-reusable-lessons"></a>

## Transfer lessons directly to a new repository

Open the destination repository and send:

~~~text
$project-os Reuse the useful failure lessons from /path/to/earlier-repository here. Prepare only lessons that fit this project, keep the source unchanged and show me one batch to review.
~~~

Codex reads both projects. It starts with lessons you've already approved for reuse. If there's a confirmed bug but no reusable note yet, Codex can draft one outside both projects. For each suggestion you see what caused the bug, why it could happen here and how you'd check. Codex removes details specific to the earlier project when it drafts a suggestion. You can read exactly what would move and flag anything private before approving it.

You get one list to review, including anything Codex skipped or found in conflict. If you're happy with it, tell Codex to apply it.

~~~text
Approved - apply the proposed additions.
~~~

You can also pick just one lesson. Codex adds what you approved, checks that a second import would skip it and verifies that the source files kept their original contents. A note in the destination records what you chose and what arrived. If two lessons have the same ID but say different things, you decide which one to keep. A project you haven't connected yet gets a setup preview first.

The lessons live in your own files. You choose when and where to take a copy. [How imports and conflicts work](REFERENCE.md#user-owned-reusable-knowledge)

## Transfer a portable bundle

When repositories are on different machines, ask Codex to prepare a portable bundle of approved reusable lessons. It previews the export location outside the source repository and produces a checked bundle after the required approval.

Supply the bundle and destination context to the destination Codex task. Ask which lessons fit, review the proposed batch and approve only those additions. The saved result should identify imported and skipped lessons, verification and the next action. A bundle does not carry permission to modify an unrelated project.

## Upgrade Project OS

Update the installation, then ask `$project-os upgrade` in each repository you want to move. Codex checks the installed version and shows you which files would change. If you've edited a file that the upgrade needs to replace, you'll see that conflict before approving the change. [Upgrade to 3.0.1](SETUP.md#upgrade-to-301)

The upgrade checks and saved checkpoint describe the actual result. Managed files, migration metadata and reviewed historical proof may change; application changes need their own authority. Conflicts stay pending. Do not simulate an upgrade by editing version or schema fields.

<a id="compact-request-table"></a>
<a id="open-and-checkpoint-a-long-task"></a>
<a id="run-a-program-for-a-multi-phase-initiative"></a>
<a id="advanced-record-a-particular-finding-and-prepare-a-lesson"></a>

## When you want more control

Ask for a durable plan when an outcome spans sessions or needs explicit acceptance conditions. Standard mode is complete for normal work. Program is optional coordination for an explicitly authorized multi-phase initiative, not a prerequisite for a long task.

The [request catalog](REFERENCE.md#project-os-requests), [plan rules](REFERENCE.md#contracts-intake-and-guarded-completion), [Program contract](REFERENCE.md#standard-and-program) and [helper syntax](REFERENCE.md#helper-summary) cover direct controls. They are available when useful, not steps you must memorize for every repair or transfer.

## Save a small result during a larger task

Ask Codex to fix a typo while the release is waiting for a device check. The checkpoint records the corrected typo and the check that is still due. A new task can recover both. If another session has already saved a decision, Codex reads the changed records and reconciles the two outcomes.

## Safety rules

An explicit read-only request stays read-only. Project OS does not grant permission to install dependencies, delete data, commit, push, deploy, publish or contact external systems. Necessary decisions remain yours; recording and checking the already authorized work belongs to the agent.
