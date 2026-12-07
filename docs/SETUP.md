# Setup

Install Engineering Project OS, then ask Codex to connect the repository you want to work in. Installation makes the skill available; connection creates or adopts that repository's working records.

This guide targets Project OS 3.0.0 source. Verify release availability and the version resolved by the chosen channel separately. Versioned URLs below require the matching published tag; a candidate checkout does not make those URLs available. Before publication, evaluate a frozen supplied candidate in isolation without replacing the installed stable copy.

## Requirements

- A local repository opened in Codex.
- Python 3.9 or newer on macOS or Linux for the deterministic helper.
- For the GitHub alternative, a Codex CLI with plugin support.

Codex inspects existing instructions and configuration. You do not need to choose packs or edit JSON.

<a id="legacy-directory"></a>

## Install from the Plugin Directory

1. Open the [Engineering Project OS card in the Plugin Directory](https://chatgpt.com/plugins/plugins_6aa793523ba481918ea921c5438d98c9) and check the version offered. It must match 3.0.0 when validating this source version.
2. Use the plus button to install, as described in [OpenAI's plugin guide](https://learn.chatgpt.com/docs/plugins).
3. Start a new Codex chat in your repository. Ask Codex to verify the selected Directory source and actual installed helper version, then [connect the repository](#connect-a-repository). An earlier installed release does not test this candidate.

<a id="2-inspect-the-repository"></a>
<a id="3-preview-and-connect"></a>
<a id="4-validate-and-restart"></a>

## Connect a repository

Open the intended repository and send:

~~~text
$project-os Help me set up Project OS for this repository and start with a safe preview.
~~~

Codex inspects Git state, instructions and existing records. It chooses a fresh setup, preserves existing instructions or adopts compatible records. You do not select the internal operation yourself.

Before writing, Codex shows the proposed files and explains what it will preserve. Review that preview and approve the proposed connection. If the root, ownership or existing instructions are ambiguous, Codex asks for the decision it needs instead of replacing them.

Codex can read project records in its standard workspace sandbox. If the host protects `.agents/` from writes, authorize the specific previewed helper operation when Codex requests it. With read-only access you can inspect the project and resume the upgrade later. Your existing installation and records stay available. [Codex permission profiles](https://developers.openai.com/codex/permissions/)

The result is a connected repository in Standard mode, with context, working records and instruction routing. Setup preserves project authority and safe unrelated namespaces. It does not open a plan, start a Program or change application code. Adoption preserves compatible records and their ownership.

After setup, Codex checks and reports the changed files. Start a new chat to load the repository instructions. Then ask for normal engineering work without a Project OS prefix.

For a read-only assessment, ask `$project-os inspect`. Exact operations are in [Reference](REFERENCE.md#project-os-requests).

<a id="upgrade-to-224"></a>
<a id="upgrade-to-230"></a>

## Upgrade to 3.0.0

Coming from 2.3.0, keep your existing repository and its records. Both releases use schema 5. Run the upgrade in each connected repository you want to move.

Update your installation first using the Directory host controls or the [GitHub](#github-marketplace-alternative) or [standalone](#standalone-codex-skill) route below. Then open the connected repository in a new Codex chat and send:

~~~text
$project-os upgrade
~~~

Codex previews the upgrade and applies the reviewed operation after authorization, then checks records and changed paths. Locally modified managed content requires an ownership decision before overwriting.

After the upgrade, Codex runs a brief. A current checkpoint from 2.2.3, 2.2.4 or 2.3.0 retains its text, completed-plan ID and freshness when only release metadata changes among its inputs. A previously stale checkpoint keeps its original bytes for reconciliation. An active plan keeps its pending approvals. Running the same upgrade again on the migrated project produces no changes.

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

The catalog comes from `main`; this checkout's plugin entry pins the source to `v3.0.0`. The published catalog can still name an earlier release, so verify the resolved source and actual helper bytes. Registering `main` does not select an uncommitted candidate checkout. For an existing marketplace registration, refresh it in Terminal:

~~~shell
codex plugin marketplace upgrade engineering-project-os
codex plugin add engineering-project-os@engineering-project-os
~~~

Start a new Codex chat afterward. Codex must verify the selected installation and helper version before connecting or upgrading a repository.

## Standalone Codex skill

After the matching tag is published, send this message in Codex chat for a skill-only installation, not Terminal:

~~~text
$skill-installer Install project-os from https://github.com/innrvoice/engineering-project-os/tree/v3.0.0/skills/project-os
~~~

Start a new chat afterward. A standalone skill is pinned to the selected tag. Continue with [connection](#connect-a-repository) or [repository upgrade](#upgrade-to-300).

## Resolve duplicate installations

To move from GitHub to Directory, install the intended Directory release first. In a new chat, have Codex verify its source, path and actual helper version. Then disable the GitHub copy, leave one installation active and start a new chat. Preserve `AGENTS.md` and `.agents/`; connecting again is unnecessary. Run `$project-os upgrade` separately if the repository needs it.

For a standalone duplicate, confirm its path and removal permission first. After switching, verify the selected copy again.

<a id="setup-boundaries"></a>

Setup grants no permission to install dependencies, delete data, commit, push, deploy or publish. Continue with [Usage](USAGE.md); exact syntax and formats belong in [Reference](REFERENCE.md).
