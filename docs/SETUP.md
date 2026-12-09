# Setup

Install Engineering Project OS, then open the project where you want to use it. You connect that project once. From then on Codex has somewhere to leave the decisions and checks the next chat will need.

Already using Project OS? [Upgrade your project in place](#upgrade-to-301) to keep the decisions and unfinished work Codex has saved.

## Requirements

- A local repository opened in Codex.
- Python 3.9 or newer on macOS or Linux for the deterministic helper.
- For the GitHub alternative, a Codex CLI with plugin support.

Codex inspects existing instructions and configuration. You do not need to choose packs or edit JSON.

<a id="legacy-directory"></a>

## Install from the Plugin Directory

1. Open the [Engineering Project OS card in the Plugin Directory](https://chatgpt.com/plugins/plugins_6aa793523ba481918ea921c5438d98c9) and check the version offered.
2. Use the plus button to install, as described in [OpenAI's plugin guide](https://learn.chatgpt.com/docs/plugins).
3. Start a new Codex chat in your repository. Ask which copy it selected and which version is installed, then [connect the repository](#connect-a-repository).

<a id="2-inspect-the-repository"></a>
<a id="3-preview-and-connect"></a>
<a id="4-validate-and-restart"></a>

## Connect a repository

Open the intended repository and send:

~~~text
$project-os Help me set up Project OS for this repository and start with a safe preview.
~~~

Codex checks the repository, reads your instructions and looks for earlier Project OS records. If it finds compatible records, it can connect those. Otherwise it shows you the files a new setup would need.

Before writing, Codex shows the proposed files and explains what it will preserve. Review that preview and approve the proposed connection. If the root, ownership or existing instructions are ambiguous, Codex asks for the decision it needs instead of replacing them.

Codex can read the project records with standard workspace access. If Codex needs permission to write to `.agents/`, approve the change you just previewed. With read-only access you can inspect the project now and finish connecting it later. [Codex permission profiles](https://developers.openai.com/codex/permissions/)

After setup, Codex checks the records and shows you which files changed. The everyday setup is called Standard. Start a new chat in the same repository to load its instructions. You can give Codex an ordinary task like "fix the missing-input crash" without a Project OS prefix.

For a read-only assessment, ask `$project-os inspect`. Exact operations are in [Reference](REFERENCE.md#project-os-requests).

<a id="upgrade-to-224"></a>
<a id="upgrade-to-230"></a>

<a id="upgrade-to-300"></a>

## Upgrade to 3.0.1

Coming from 2.3.0 or 3.0.0, keep your existing repository and its records. These releases use schema 5. Run the upgrade in each connected repository you want to move.

Update your installation first using the Directory host controls or the [GitHub](#github-marketplace-alternative) or [standalone](#standalone-codex-skill) route below. Then open the connected repository in a new Codex chat and send:

~~~text
$project-os upgrade
~~~

Codex previews the upgrade and applies the reviewed operation after authorization, then checks records and changed paths. Locally modified managed content requires an ownership decision before overwriting.

After the upgrade, Codex checks where you left off. With 2.2.3, 2.2.4 or 2.3.0, an up-to-date progress note keeps its wording and still names any plan you finished, provided only the release information changed. If the note was already out of date, Codex keeps the original so you can see what changed. Pending decisions stay open. Running the same upgrade again leaves the files as they are.

If a finished plan used a file such as `AGENTS.md` as evidence, the preview shows where its original bytes will be saved. The upgrade can then update the working file and the plan still verifies against the copy it approved. If an open plan relies on the file, Codex shows you which check needs attention first.

## Legacy finding proof ownership

Some repositories using 2.2.3 need an explicit review to distinguish earlier helper proofs from project-owned fields. Codex prepares that review and preserves the original data. If upgrade changes a file used as evidence, it also identifies the exact historical bytes that need archival consent. Missing proof or unclear ownership blocks the operation.

The [technical ownership contract](REFERENCE.md#legacy-finding-proof-ownership) describes `--finding-proof-review` and [historical snapshots](REFERENCE.md#historical-evidence-snapshots-during-upgrade). You do not need to assemble that JSON for the ordinary upgrade request.

<a id="1-install-in-codex-from-github"></a>

## GitHub marketplace alternative

Use the GitHub marketplace if you prefer that distribution route. Run these commands in Terminal:

~~~shell
codex plugin marketplace add innrvoice/engineering-project-os --ref main
codex plugin add engineering-project-os@engineering-project-os
~~~

The first command adds the catalog from `main`. The second installs the release pinned in that catalog. If you've already added the marketplace, refresh it in Terminal.

~~~shell
codex plugin marketplace upgrade engineering-project-os
codex plugin add engineering-project-os@engineering-project-os
~~~

Start a new Codex chat afterward. Codex must verify the selected installation and helper version before connecting or upgrading a repository.

## Standalone Codex skill

To install just the skill, send this message in a Codex chat.

~~~text
$skill-installer Install project-os from https://github.com/innrvoice/engineering-project-os/tree/v3.0.1/skills/project-os
~~~

Start a new chat afterward. A standalone skill is pinned to the selected tag. Continue with [connection](#connect-a-repository) or [repository upgrade](#upgrade-to-301).

## Resolve duplicate installations

To move from GitHub to Directory, install the intended Directory release first. In a new chat, have Codex verify its source, path and actual helper version. Then disable the GitHub copy, leave one installation active and start a new chat. Preserve `AGENTS.md` and `.agents/`; connecting again is unnecessary. Run `$project-os upgrade` separately if the repository needs it.

For a standalone duplicate, confirm its path and removal permission first. After switching, verify the selected copy again.

<a id="setup-boundaries"></a>

Setup grants no permission to install dependencies, delete data, commit, push, deploy or publish. Continue with [Usage](USAGE.md); exact syntax and formats belong in [Reference](REFERENCE.md).
