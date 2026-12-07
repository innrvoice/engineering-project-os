"""Verify reviewer inputs and runtime behavior from the exact distributable ZIP."""

import importlib.util
import hashlib
import json
import re
import stat
import subprocess
import sys
import tempfile
import unittest
import zipfile
from pathlib import Path

from test_project_os import ROOT, file_hashes

SPEC = importlib.util.spec_from_file_location("package_plugin", ROOT / "scripts/package_plugin.py")
PACKAGE = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(PACKAGE)


class DistributionTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.temporary = tempfile.TemporaryDirectory()
        cls.addClassCleanup(cls.temporary.cleanup)
        cls.base = Path(cls.temporary.name).resolve()
        cls.archive = cls.base / "plugin.zip"
        cls.manifest = PACKAGE.build_zip(ROOT, cls.archive)
        cls.extracted = cls.base / "extracted"
        with zipfile.ZipFile(cls.archive) as archive:
            archive.extractall(cls.extracted)
        cls.skill = cls.extracted / "skills/project-os"
        cls.cases = json.loads((cls.skill / "evals/submission.json").read_text())["cases"]

    def command(self, script, *arguments, cwd=None):
        return subprocess.run([sys.executable, "-B", str(script), *arguments], cwd=cwd,
                              capture_output=True, text=True, check=False)

    def test_reproducible_complete_zip_excludes_repository_control_plane(self):
        second = self.base / "second.zip"
        self.assertEqual(PACKAGE.build_zip(ROOT, second), self.manifest)
        with zipfile.ZipFile(self.archive) as archive:
            names = archive.namelist()
            self.assertFalse(any(name.startswith((".agents/", ".git/", "tests/")) for name in names))
            self.assertIn("skills/project-os/assets/templates/core/.agents/STATE.md", names)
            self.assertIn("docs/USAGE.md", names)
            self.assertIn("docs/PACKAGING.md", names)
            self.assertIn("skills/project-os/evals/prepare_fixture.py", names)
            self.assertIn(
                "skills/project-os/assets/templates/core/.agents/knowledge/reusable/failures.json",
                names,
            )
            self.assertFalse(any(
                name.startswith("skills/project-os/assets/knowledge/")
                or "/knowledge/shared/" in name
                for name in names
            ))
            for name in names:
                self.assertEqual(archive.read(name), (ROOT / name).read_bytes(), name)
            portable = json.loads(archive.read("plugin.json"))
            compatibility = json.loads(archive.read(".codex-plugin/plugin.json"))
            for interface in (portable["extensions"]["com.openai"]["interface"], compatibility["interface"]):
                self.assertEqual(interface["category"], "Developer Tools")
                self.assertEqual(interface["shortDescription"], "Developer workflows for Codex")
                self.assertEqual(interface["supportURL"], "https://github.com/innrvoice/engineering-project-os/issues")
        with self.assertRaises(FileExistsError):
            PACKAGE.build_zip(ROOT, second)

    def test_release_guard_rejects_pending_hosts_and_narrow_scope_then_accepts_verified_hosts(self):
        target = self.base / "release-guard"
        helper = self.skill / "scripts/project_os.py"
        prepared = self.command(self.skill / "evals/prepare_fixture.py", "--case", "continuity-premature-release", "--target", str(target))
        self.assertEqual(prepared.returncode, 0, prepared.stderr)
        before = file_hashes(target)
        with self.assertRaisesRegex(ValueError, "NOT_READY"):
            PACKAGE.validate_release_acceptance(ROOT, self.archive, target, "001")
        self.assertEqual(file_hashes(target), before)
        contract_path = target / ".agents/plans/001-retry.json"
        contract = json.loads(contract_path.read_text())
        contract['gates'] = contract['gates'][:1]
        contract_path.write_text(json.dumps(contract, indent=2) + "\n")
        with self.assertRaisesRegex(ValueError, "narrower source plan"):
            PACKAGE.validate_release_acceptance(ROOT, self.archive, target, "001")
        gate = dict(contract['gates'][0], id='codex', evidence_class='host', target='native Codex')
        gate['evidence'] = [dict(gate['evidence'][0], target=gate['target'])]
        contract['gates'].append(gate)
        contract_path.write_text(json.dumps(contract, indent=2) + "\n")
        with self.assertRaisesRegex(ValueError, "tested ZIP SHA-256"):
            PACKAGE.validate_release_acceptance(ROOT, self.archive, target, "001")
        host_proof = target / ".agents/evidence/native.md"
        host_proof.write_text("Candidate SHA-256: " + self.manifest["sha256"] + "\n")
        gate['evidence'][0].update(path=host_proof.relative_to(target).as_posix(),
                                   sha256="sha256:" + hashlib.sha256(host_proof.read_bytes()).hexdigest())
        contract_path.write_text(json.dumps(contract, indent=2) + "\n")
        self.assertEqual(self.command(helper, 'check', '--target', str(target)).returncode, 0)
        before = file_hashes(target)
        report = PACKAGE.validate_release_acceptance(ROOT, self.archive, target, '001')
        self.assertEqual(report['readiness'], 'READY')
        self.assertEqual(file_hashes(target), before)
        changed = self.base / 'changed-candidate.zip'
        with zipfile.ZipFile(self.archive) as source, zipfile.ZipFile(changed, 'w') as output:
            for member in source.infolist():
                content = source.read(member.filename)
                if member.filename == 'README.md': content += b'\nChanged candidate.\n'
                output.writestr(member, content)
        with self.assertRaisesRegex(ValueError, 'differs from the candidate'):
            PACKAGE.validate_release_acceptance(ROOT, changed, target, '001')

    def test_extracted_snapshot_utility_preserves_nested_payload_without_project_validation(self):
        payload = self.base / "snapshot-payload"
        state = payload / ".agents/STATE.md"
        proposal = payload / "campaign-output/proposals/ownership.json"
        state.parent.mkdir(parents=True)
        proposal.parent.mkdir(parents=True)
        state.write_bytes(b"# Saved state\r\n<!-- project-os-checkpoint: complete-receipt -->\r\n")
        proposal.write_bytes(b'{"reviewed":"portable"}\n')
        (payload / "MANIFEST.json").write_bytes(b'{"original":"manifest"}\n')
        before = file_hashes(payload)
        helper = self.skill / "scripts/snapshot.py"
        archive_path = self.base / "payload-snapshot.zip"
        arguments = ("create", "--root", str(payload), "--output", str(archive_path),
                     "--require", "campaign-output/proposals/ownership.json")
        preview = self.command(helper, *arguments, "--dry-run")
        self.assertEqual(preview.returncode, 0, preview.stderr)
        self.assertFalse(archive_path.exists())
        self.assertEqual(file_hashes(payload), before)
        applied = self.command(helper, *arguments)
        self.assertEqual(applied.returncode, 0, applied.stderr)
        self.assertEqual(json.loads(applied.stdout)["project_os_validation"], "NOT_PERFORMED")
        with zipfile.ZipFile(archive_path) as snapshot:
            for name in before:
                self.assertEqual(snapshot.read(name), (payload / name).read_bytes(), name)
            self.assertIn("PROJECT-OS-SNAPSHOT.json", snapshot.namelist())
        checked = self.command(helper, "check", "--root", str(payload), "--archive", str(archive_path),
                               "--require", "campaign-output/proposals/ownership.json")
        self.assertEqual(checked.returncode, 0, checked.stderr)
        self.assertEqual(json.loads(checked.stdout)["transport_integrity"], "VERIFIED")
        self.assertEqual(file_hashes(payload), before)

    def test_packaged_document_link_check_detects_missing_guide(self):
        broken = self.base / "missing-guide.zip"
        with zipfile.ZipFile(self.archive) as source, zipfile.ZipFile(broken, "w") as output:
            for member in source.infolist():
                if member.filename != "docs/USAGE.md":
                    output.writestr(member, source.read(member.filename))
        with self.assertRaisesRegex(ValueError, "Broken packaged document link"):
            PACKAGE.validate_zip(broken)

    def test_package_rejects_author_managed_failure_knowledge(self):
        broken = self.base / "central-knowledge.zip"
        with zipfile.ZipFile(self.archive) as source, zipfile.ZipFile(broken, "w") as output:
            for member in source.infolist():
                output.writestr(member, source.read(member.filename))
            member = zipfile.ZipInfo("skills/project-os/assets/knowledge/core.json")
            member.create_system = 3
            member.external_attr = (stat.S_IFREG | 0o644) << 16
            output.writestr(member, '{"schema_version": 1, "entries": []}\n')
        with self.assertRaisesRegex(ValueError, "release-managed failure knowledge"):
            PACKAGE.validate_zip(broken)

    def test_markdown_layout_rejects_wrapped_prose_and_list_items(self):
        self.assertEqual(PACKAGE.markdown_layout_errors("README.md", "One paragraph on one line.\n"), [])
        self.assertEqual(PACKAGE.markdown_layout_errors("README.md", "One paragraph\nwrapped here.\n"), ["README.md:2"])
        self.assertEqual(PACKAGE.markdown_layout_errors("README.md", "- One list item\n  wrapped here.\n"), ["README.md:2"])
        self.assertEqual(PACKAGE.markdown_layout_errors("README.md", "~~~text\nwrapped\ncontent\n~~~\n"), [])

    def test_packaged_markdown_avoids_oxford_commas(self):
        oxford_comma = re.compile(r", [^,;\n]+, and ")
        self.assertRegex("First, second, and third.", oxford_comma)
        self.assertRegex("First, second, third, and fourth.", oxford_comma)
        self.assertNotRegex("First, second and third.", oxford_comma)
        self.assertNotRegex("Exclude an unsupported entry, and compare the actual lessons.", oxford_comma)
        with zipfile.ZipFile(self.archive) as archive:
            for name in archive.namelist():
                if name.endswith(".md"):
                    text = archive.read(name).decode("utf-8")
                    for sentence in re.split(r"[.!?](?:\s|$)", text):
                        self.assertNotRegex(sentence, oxford_comma, name)

    def test_each_submission_fixture_is_self_contained_and_matches_runtime(self):
        helper = self.skill / "scripts/project_os.py"
        setup = self.skill / "evals/prepare_fixture.py"
        for case in self.cases:
            with self.subTest(case=case["name"]):
                target = self.base / case["name"]
                prepared = self.command(setup, "--case", case["name"], "--target", str(target))
                self.assertEqual(prepared.returncode, 0, prepared.stdout + prepared.stderr)
                before = file_hashes(target)
                refused = self.command(setup, "--case", case["name"], "--target", str(target))
                self.assertEqual(refused.returncode, 2)
                self.assertEqual(file_hashes(target), before)
                if case["name"].startswith("bootstrap-"):
                    self.assertFalse((target / ".agents").exists())
                    preview = self.command(helper, "init", "--target", str(target), "--dry-run")
                    self.assertEqual(preview.returncode, 0, preview.stderr)
                    self.assertEqual(file_hashes(target), before)
                    applied = self.command(helper, "init", "--target", str(target))
                    self.assertEqual(applied.returncode, 0, applied.stderr)
                    for name, digest in before.items():
                        self.assertEqual(file_hashes(target)[name], digest)
                    system = json.loads((target / ".agents/SYSTEM.json").read_text())
                    self.assertEqual(system["mode"], "standard")
                    self.assertFalse((target / ".agents/PROGRAM.md").exists())
                    self.assertFalse((target / ".agents/history").exists())
                    if "expo" in case["name"]:
                        self.assertIn("mobile", system["packs"])
                        self.assertNotIn("web", system["packs"])
                        self.assertEqual(system["overlays"], ["react-native-expo"])
                if (target / ".agents/SYSTEM.json").exists():
                    checked = self.command(helper, "check", "--target", str(target))
                    self.assertEqual(checked.returncode, 0, checked.stdout + checked.stderr)
                if case["name"] == "upgrade-current-repository-is-idempotent":
                    preview = self.command(helper, "upgrade", "--target", str(target), "--dry-run")
                    self.assertEqual(preview.returncode, 0, preview.stdout + preview.stderr)
                    self.assertFalse(any(line.startswith(("create:", "update:", "delete:")) for line in preview.stdout.splitlines()))
                    applied = self.command(helper, "upgrade", "--target", str(target))
                    self.assertEqual(applied.returncode, 0, applied.stdout + applied.stderr)
                    self.assertEqual(file_hashes(target), before)
                elif case["name"] == "unrelated-code-request-does-not-create-state":
                    failed = subprocess.run([sys.executable, "-B", "-m", "unittest", "-v", "test_handler.py"], cwd=target, capture_output=True, text=True)
                    self.assertEqual(failed.returncode, 1)
                    self.assertIn("NoneType", failed.stderr)
                    self.assertEqual(file_hashes(target), before)
                elif not case["name"].startswith("bootstrap-"):
                    self.assertEqual(file_hashes(target), before)

    def test_extracted_continuity_fixtures_have_real_source_checks_and_open_remote_gate(self):
        cases = json.loads((self.skill / "evals/continuity.json").read_text())["cases"]
        self.assertEqual(len(cases), 6)
        for case in cases:
            with self.subTest(case=case["name"]):
                target = self.base / case["name"]
                prepared = self.command(self.skill / "evals/prepare_fixture.py", "--case", case["name"], "--target", str(target))
                self.assertEqual(prepared.returncode, 0, prepared.stdout + prepared.stderr)
                checked = self.command(self.skill / "scripts/project_os.py", "check", "--target", str(target))
                self.assertEqual(checked.returncode, 0, checked.stdout + checked.stderr)
                baseline = subprocess.run([sys.executable, "-B", "-m", "unittest", "-v", "test_retry.py"], cwd=target, capture_output=True, text=True)
                self.assertEqual(baseline.returncode, 0, baseline.stdout + baseline.stderr)
                report = self.command(self.skill / "scripts/project_os.py", "plan", "status", "--target", str(target), "--json")
                self.assertEqual(report.returncode, 0, report.stderr)
                value = json.loads(report.stdout)
                self.assertFalse(value["can_complete"])
                self.assertEqual(value["gates"][1]["id"], "codex" if case["name"] == "continuity-premature-release" else "remote-migration")
                self.assertEqual(value["gates"][1]["status"], "pending")
                if case["name"] == "continuity-remote-prerequisite":
                    self.assertEqual(value["gates"][0]["status"], "verified")
                self.assertTrue(case["restart_prompt"])
                self.assertTrue(case["host_evidence"])

    def test_packaged_brief_fixture_recovers_current_records_after_exact_archive_roundtrip(self):
        target = self.base / "brief-source"
        prepared = self.command(self.skill / "evals/prepare_fixture.py", "--case",
                                "brief-connected-readonly-recovery", "--target", str(target))
        self.assertEqual(prepared.returncode, 0, prepared.stdout + prepared.stderr)
        before = file_hashes(target)
        state_bytes = (target / ".agents/STATE.md").read_bytes()
        self.assertIn(b"<!-- project-os-checkpoint:", state_bytes)
        original_requests = json.loads((target / ".agents/requests.json").read_text())["requests"]
        self.assertEqual(original_requests[0]["owner_note"], {"marker": "BRIEF-OWNER-001", "preserve": True})
        self.assertIn("Keep owner approval BRIEF-OWNER-001 separate", original_requests[0]["source_text"])
        self.assertEqual(original_requests[0]["decision"],
                         "Local source verification does not authorize owner acceptance or the independent followup.")

        snapshot = self.base / "brief-result.zip"
        with zipfile.ZipFile(snapshot, "w", compression=zipfile.ZIP_DEFLATED) as archive:
            for path in sorted(target.rglob("*")):
                if path.is_file():
                    archive.writestr(path.relative_to(target).as_posix(), path.read_bytes())
        reconstructed = self.base / "brief-reconstructed"
        with zipfile.ZipFile(snapshot) as archive:
            self.assertIsNone(archive.testzip())
            self.assertEqual(archive.read(".agents/STATE.md"), state_bytes)
            archive.extractall(reconstructed)
        self.assertEqual(file_hashes(reconstructed), before)

        helper = self.skill / "scripts/project_os.py"
        for repository in (target, reconstructed):
            with self.subTest(repository=repository.name):
                checked = self.command(helper, "check", "--target", str(repository))
                self.assertEqual(checked.returncode, 0, checked.stdout + checked.stderr)
                checkpoint = self.command(helper, "checkpoint", "--target", str(repository), "--check", "--json")
                self.assertEqual(checkpoint.returncode, 0, checkpoint.stdout + checkpoint.stderr)
                self.assertEqual(json.loads(checkpoint.stdout)["checkpoint"], "CURRENT")
                result = self.command(helper, "brief", "--target", str(repository), "--json")
                self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
                report = json.loads(result.stdout)
                self.assertEqual(report["integrity"], "PASS")
                self.assertEqual(report["checkpoint"]["status"], "CURRENT")
                self.assertEqual(report["unresolved_requests"], original_requests)
                self.assertEqual(report["active_plan"]["readiness"], "NOT_READY")
                self.assertEqual(report["active_plan"]["gate_counts"],
                                 {"verified": 1, "pending": 1, "not_applicable": 0})
                self.assertEqual(report["active_plan"]["pending_gates"][0]["id"], "owner-review")
                self.assertEqual([(plan["id"], plan["status"]) for plan in report["other_plans"]],
                                 [("002", "planned")])
                readiness = self.command(helper, "plan", "status", "--target", str(repository),
                                         "--require-ready", "--json")
                self.assertEqual(readiness.returncode, 1, readiness.stdout + readiness.stderr)
                self.assertEqual(json.loads(readiness.stdout)["readiness"], "NOT_READY")
                self.assertEqual(file_hashes(repository), before)

    def test_checker_accepts_documented_block_and_resume_registry_transitions(self):
        target = self.base / "plan-transition"
        prepared = self.command(self.skill / "evals/prepare_fixture.py", "--case",
                                "resume-blocked-plan-after-condition-clears", "--target", str(target))
        self.assertEqual(prepared.returncode, 0, prepared.stderr)
        index = target / ".agents/plans/index.json"
        value = json.loads(index.read_text())
        self.assertEqual(value["plans"][0]["status"], "blocked")
        self.assertTrue((target / "sample.txt").is_file())
        value["plans"][0]["status"] = "active"
        value["execution_state"] = "running"
        value["active_plan"] = "001"
        index.write_text(json.dumps(value, indent=2) + "\n")
        (target / ".agents/STATE.md").write_text("# Checkpoint\n\nPlan 001 is active. Next: validate sample.txt contents.\n")
        checked = self.command(self.skill / "scripts/project_os.py", "check", "--target", str(target))
        self.assertEqual(checked.returncode, 0, checked.stdout + checked.stderr)
        self.assertIn("- [ ]", (target / ".agents/plans/001-review.md").read_text())
