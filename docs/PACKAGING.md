# Release packaging

For Engineering Project OS 3.0.0, build the exact ZIP once and record its SHA-256. Directory is the primary installation channel. The [setup guide](SETUP.md) covers the GitHub and standalone alternatives.

## Prepare a candidate and verify it before release

Run these commands from the source checkout. Choose a new output path outside the repository.

~~~shell
python3 -B -m unittest discover -s tests -v
python3 -B scripts/package_plugin.py --output "$candidate"
python3 -B scripts/package_plugin.py --check "$candidate"
~~~

Inspect the staged file list with `scripts/check_public_tree.py` and run `git diff --cached --check`. The ZIP includes the manifests, bundled skill, public guides, assets and release scripts. Local project records stay private. The packager verifies paths, checksums, metadata, relative documentation links and Markdown layout.

## Version and schema contract

The helper owns the release version and repository schema. Match both manifests and the pinned marketplace ref to the release version. Keep repository schema 5, plan index schema 2 and contract, request and brief schemas 1. Check upgrade against the actual published 2.3.0 with current, stale, conflicting and previously completed projects. Preview, inspect the byte differences and repeat the upgrade to confirm idempotence. Preserve original proof hashes, owner choices and existing provenance.

## Selected metadata

Both manifest interfaces describe the same Codex workflow. Skill policy selects CODEX and permits implicit invocation. Keep starter prompts short enough to fit their host.

The plugin card gets its text from `plugin.json` and `.codex-plugin/plugin.json`. Its icons are `assets/icon.svg` and `assets/logo.svg`. The standalone skill uses the icons named in `skills/project-os/agents/openai.yaml`.

Use the apricot tile (#FFB08A) and plum ink (#30253A) for plugin icons. Both SVGs use the standard mark by default. At a display width of 16 CSS pixels or less, a media query selects a drawing with wider gaps and a larger central dot. Check both assets at 16, 24 and 32 CSS pixels. A host that rasterizes once and resizes the bitmap can show the standard drawing at every size. [OpenAI icon requirements](https://developers.openai.com/plugins/deploy/submission)

On the GitHub cover the apricot mark sits directly on the plum background. The title uses Avenir Next Demi Bold and the supporting line uses Helvetica Neue. Warm paper (#FAF5EF) is the text color. Export the PNG with the title font available and check the uploaded artwork at 320 by 160.

GitHub uses a separate image when someone shares a link to the repository. Edit [the SVG source](../assets/social-preview.svg) and export [the PNG](../assets/social-preview.png) at 1280 by 640, under 1 MB. To change the live preview, open the repository's **Settings**, find **Social preview**, choose **Edit**, then **Upload an image** and select the PNG. GitHub keeps the upload in the repository settings. [GitHub's social preview guide](https://docs.github.com/en/repositories/managing-your-repositorys-settings-and-features/customizing-your-repository/customizing-your-repositorys-social-media-preview)

## Continuity and host checks

Load the frozen candidate in an isolated native Codex session. In a connected project, record a requirement, cancel it, make a small repair and review a reusable lesson. Open a fresh chat with only the saved workspace and check what it recovers. Include a side task while a plan is active and a save after another chat has changed the records. Keep the observed files, ZIP digest and identity of the selected skill with the results. The source repository's `evals/release-comparison.md` describes the separate comparisons with ordinary Codex and published 2.3.0.

## Required pre-publication acceptance guard

~~~shell
python3 -B scripts/package_plugin.py --check "$candidate" --acceptance-target "$records" --plan-id "$plan"
~~~

The release contract includes local and upgrade checks, the comparison, native host evidence, CI and exact-commit Code and Security reviews. Attach a verified host gate with target `native Codex`. Its evidence contains a line `Candidate SHA-256: <64 lowercase hex digits>` naming the tested ZIP. The packaging guard checks record integrity, readiness and artifact identity. Independently evaluate what the evidence demonstrates.

## Discovery checks

Use the cases bundled in `skills/project-os/evals/`. Include ordinary one-session coding, unavailable execution and recovery of a long open requirement. Verify the selected installed skill in a fresh Codex task.

## Required final-commit Codex Review

CI completion and Codex Review completion are separate prerequisites. Before merge or publication, verify both Codex code and security review have completed for the exact final source commit and every remark has a recorded disposition. Missing, running, unknown or wrong-commit review is NOT_READY. A later source commit invalidates the previous review. Local reviews and passing tests do not replace the configured GitHub review.

Run an independently trusted copy of the read-only guard outside the candidate checkout with Python isolated mode (`-I`). The PR checkout is data only: never execute its guard, packaging code or helper to establish review readiness. Choose the guard's immutable source commit and literal SHA-256 through an owner-approved trusted channel, independently of the candidate PR; a hash supplied by that PR is not a trust anchor. A previously reviewed guard can verify a newer candidate. If no trusted guard is available, stop with NOT_READY and obtain or independently review one before proceeding.

Use owner-trusted absolute paths for Python, Git and `gh` and a locally prepared checkout whose Git metadata, configuration and execution environment are trusted. Replace every placeholder below with the reviewed values; this recipe restricts bootstrap command lookup, extracts bytes from the separately trusted source, verifies them before execution and retains the external copy for the final checks:

~~~shell
(
set -eu
PATH='/usr/bin:/bin'
export PATH
trusted_python='/absolute/path/to/trusted/python3'
trusted_git='/absolute/path/to/trusted/git'
trusted_gh='/absolute/path/to/trusted/gh'
trusted_source='/path/to/owner-trusted/source-repository'
trusted_commit='<owner-trusted-immutable-commit-sha>'
trusted_sha256='<independently-trusted-64-digit-guard-sha256>'
guard_dir=$(mktemp -d "${TMPDIR:-/tmp}/project-os-review-guard.XXXXXXXX")
"$trusted_git" --no-replace-objects -C "$trusted_source" show "${trusted_commit}:scripts/check_codex_review.py" > "$guard_dir/check_codex_review.py"
"$trusted_python" -I -B - "$guard_dir/check_codex_review.py" "$trusted_sha256" <<'PY'
import hashlib
import pathlib
import sys

actual = hashlib.sha256(pathlib.Path(sys.argv[1]).read_bytes()).hexdigest()
if actual != sys.argv[2]:
    raise SystemExit('NOT_READY: trusted guard SHA-256 mismatch')
PY
chmod 400 "$guard_dir/check_codex_review.py"
chmod 500 "$guard_dir"
printf 'Retain trusted guard: %s\n' "$guard_dir/check_codex_review.py"
"$trusted_python" -I -B "$guard_dir/check_codex_review.py" --git "$trusted_git" --gh "$trusted_gh" --repo innrvoice/engineering-project-os --pr <number> --head <full-final-commit-sha> --target /path/to/clean/reviewed-checkout --dispositions /path/to/private/dispositions.json --json
)
~~~

The external directory must be outside `--target` and protected from untrusted writers. Read-only permissions prevent accidental edits; they do not establish provenance or protect against the file owner replacing it. Recheck the independently trusted hash before every invocation, retain the path and verified hash with the result and never refresh the guard from candidate bytes. The guard rejects non-isolated CLI launches before its own ordinary imports and rejects a runner whose resolved path is inside `--target`, including symlink aliases. These checks do not make an untrusted script trustworthy or prevent Python startup hooks that ran before an unsafe non-isolated launch. Programmatic imports are for trusted callers such as the unit suite, not candidate-provided launchers.

Before any subprocess, the guard requires explicit owner-trusted absolute `--git` and `--gh` paths, then binds both to resolved executable files outside `--target`; candidate paths and aliases into the checkout are rejected. Omitting either argument fails before any tool executes. The CLI and programmatic Live interface never select tools from inherited `PATH`. Commands use only the bound absolute paths and a child `PATH` containing their trusted directories plus `/usr/bin` and `/bin`. The result records tool byte hashes, identity and modes; changes during the operation block READY, including changes after the last source command. Absolute paths outside the checkout do not establish trust by themselves: the owner must select trusted tools and protect them from untrusted writers.

The guard requires the canonical bot's completed final-head code/security status, no unresolved findings or review threads and a disposition for every marked bot finding across the PR history. With no findings, the disposition file is optional. It fails closed on missing API access, timeout, incomplete pagination, changed source, changed proof or concurrent review state. It does not merge, resolve threads or publish. Run it immediately before merge and again before publication using the retained reviewed checkout; verify the squash-merged tree matches that reviewed source.

Every required package file and directory tree must exist and every actual package input must belong to the reviewed HEAD, including files hidden by Git ignore rules. The guard independently inventories the package's fixed files and directory trees before and after review validation, rejects missing or unreviewed inputs, symlinks and included non-regular entries and preserves the packager's regular cache exclusions. Ignored private working records outside package inputs remain allowed.

Dispositions stay private and bind the repository, PR, reviewed head, exact comment body and local verification evidence. Each finding uses its real comment URL, `decision: fixed` or `decision: rejected`, a reason, `comment_sha256: sha256:<actual-comment-body-digest>` and `evidence: [{path: <repository-relative-proof>, sha256: sha256:<actual-file-digest>}]`. The top-level fields are `schema_version: 1`, `repository`, `pr`, `reviewed_head` and `findings`. An accepted-risk declaration or a resolved thread alone is insufficient. Refresh review after fixes, address every remark and preserve the actual guard result as the separate acceptance evidence.

## Release sequence

1. Freeze and check the source and ZIP. Retain real migration, native acceptance and comparative results.
2. Open the PR for CI and independent Code and Security reviews. Address remarks and verify the final reviewed commit.
3. With owner authorization and both release guards passing, submit the reviewed ZIP to the Directory. Wait until the public listing offers 3.0.0 and verify it there.
4. Once 3.0.0 is available in the Directory, run the required guards immediately before merge and publication. With owner authorization, update GitHub. Confirm the merged tree matches the reviewed tree, verify the tag and download hash and check the Social Preview in repository settings.

## Release notes

Describe observed behavior and measured limits. Report open host or review obligations explicitly.

## Directory publication

Verify the offered version, selected skill and installation in the [Directory listing](https://chatgpt.com/plugins/plugins_6aa793523ba481918ea921c5438d98c9). A tagged GitHub release and Directory availability have separate publication evidence.
