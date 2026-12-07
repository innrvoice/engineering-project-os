"""Cross-session decisions and migration of a verified schema-5 handoff."""

import json
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from test_project_os import PROJECT_OS as P, SCRIPT, file_hashes, run_cli
from test_reusable_knowledge import write_json


SIDE_TASK = {
    "outcome": "Fixed the README link.",
    "verified": "Checked the link target.",
    "remaining": "Nothing remains for the link.",
    "next_action": "Await the next request.",
}


class SessionHandoffTest(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.parent = Path(self.temp.name).resolve()
        self.root = self.parent / "project"
        self.root.mkdir()
        self.state = self.root / ".agents/STATE.md"
        self.assertEqual(run_cli("init", "--target", str(self.root), "--packs", "none").returncode, 0)

    def brief(self):
        return json.loads(run_cli("brief", "--target", str(self.root), "--json").stdout)

    def save(self, base, fields=SIDE_TASK, *options):
        args = [sys.executable, "-B", str(SCRIPT), "checkpoint", "--target", str(self.root), "--input", "-", "--json", *options]
        if base is not None:
            args.extend(["--expect-base", base])
        return subprocess.run(args, input=json.dumps(fields), text=True, capture_output=True, check=False)

    def test_connected_workflow_contains_an_executable_short_save_example(self):
        workflow = (self.root / ".agents/WORKFLOW.md").read_text()
        example = re.search(r"""checkpoint --target "\$repo" --input - --expect-base "\$base" --json <<'JSON'\n(.*)\nJSON""", workflow)
        self.assertIsNotNone(example)
        result = self.save(self.brief()["base"], json.loads(example.group(1)))
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(json.loads(result.stdout)["checkpoint"], "CURRENT")

    def test_two_writers_cannot_replace_one_anothers_decisions(self):
        base = self.brief()["base"]
        with ThreadPoolExecutor(max_workers=2) as pool:
            writers = [pool.submit(self.save, base, dict(SIDE_TASK, outcome=outcome)) for outcome in ("First.", "Second.")]
            results = [writer.result() for writer in writers]
        self.assertEqual(sum(result.returncode == 0 for result in results), 1)
        winner = ("First.", "Second.")[0 if results[0].returncode == 0 else 1]
        self.assertIn("Outcome: " + winner, self.state.read_text())
        self.assertEqual(self.brief()["checkpoint"]["status"], "CURRENT")

    def test_changed_authority_invalidates_cached_base_even_with_current_receipt(self):
        self.assertEqual(self.save(self.brief()["base"]).returncode, 0)
        cached = self.brief()["base"]
        context = self.root / ".agents/CONTEXT.md"
        context.write_text(context.read_text() + "\nOwner must review the device run.\n")
        expected = file_hashes(self.root)
        self.assertEqual(self.brief()["checkpoint"]["status"], "CURRENT")
        self.assertNotEqual(self.brief()["base"], cached)
        self.assertIn("base changed", self.save(cached).stderr)
        self.assertEqual(file_hashes(self.root), expected)

    def test_short_save_recovers_after_recording_a_finding(self):
        self.assertEqual(self.save(self.brief()["base"]).returncode, 0)
        cached = self.brief()["base"]
        proof_path = ".agents/evidence/repro.md"
        (self.root / proof_path).write_text("Synthetic test: the stored link returns an unexpected result.\n")
        finding = self.parent / "finding.json"
        write_json(finding, {"title": "Link check failed", "status": "confirmed", "impact": "Cannot continue setup.",
                             "evidence": [proof_path], "required_check": "Verify the corrected link."})
        recorded = run_cli("finding", "record", "--target", str(self.root), "--input", str(finding))
        self.assertEqual(recorded.returncode, 0, recorded.stderr)
        self.assertNotEqual(self.save(cached).returncode, 0)
        reconciled = self.brief()
        self.assertEqual(reconciled["checkpoint"]["status"], "STALE")
        saved = self.save(reconciled["base"], dict(SIDE_TASK, outcome="Reconciled the link and F-001."))
        self.assertEqual(saved.returncode, 0, saved.stderr)
        self.assertEqual(json.loads(saved.stdout)["checkpoint"], "CURRENT")
        self.assertIn("F-001", self.state.read_text())

    def test_preview_invalid_fields_and_malformed_owner_preserve_project(self):
        before = file_hashes(self.root)
        base = self.brief()["base"]
        preview = self.save(base, SIDE_TASK, "--dry-run")
        self.assertEqual(json.loads(preview.stdout)["checkpoint"], "PREVIEW")
        for fields in ({}, dict(SIDE_TASK, outcome="a\nb"), dict(SIDE_TASK, remaining=""), [1]):
            self.assertNotEqual(self.save(base, fields).returncode, 0)
        self.assertNotEqual(self.save(None).returncode, 0)
        self.assertEqual(file_hashes(self.root), before)
        (self.root / ".agents/requests.json").write_text("broken\n")
        broken = file_hashes(self.root)
        self.assertIsNone(self.brief()["base"])
        self.assertNotEqual(self.save(base).returncode, 0)
        self.assertEqual(file_hashes(self.root), broken)

    def test_side_task_keeps_the_active_plans_actual_owner_action(self):
        prepared = self.parent / "active"
        fixture = SCRIPT.parents[1] / "evals/prepare_fixture.py"
        subprocess.run([sys.executable, "-B", str(fixture), "--case", "continuity-premature-release",
                        "--target", str(prepared)], check=True, capture_output=True)
        self.root = prepared
        self.state = prepared / ".agents/STATE.md"
        report = self.brief()
        expected = report["active_plan"]["pending_gates"][0]["next_action"]
        before = file_hashes(prepared)
        saved = self.save(report["base"])
        self.assertEqual(saved.returncode, 0, saved.stderr)
        self.assertIn("Outcome: Fixed the README link.", self.state.read_text())
        self.assertIn("Next action: " + expected, self.state.read_text())
        self.assertEqual(self.brief()["active_plan"], report["active_plan"])
        after = file_hashes(prepared)
        self.assertEqual([p for p in before if after[p] != before[p]], [".agents/STATE.md"])

    def test_current_schema5_checkpoint_migrates_but_stale_proof_does_not(self):
        for version in ("2.2.3", "2.2.4", "2.3.0"):
            with self.subTest(version=version):
                project = self.parent / version
                shutil.copytree(self.root, project)
                self.check_published_handoff_upgrade(project, version)

    def check_published_handoff_upgrade(self, project, version):
        system_path = project / ".agents/SYSTEM.json"
        system = json.loads(system_path.read_text())
        system["project_os_version"] = version
        write_json(system_path, system)
        index = json.loads((project / system["paths"]["plans"]).read_text())
        owners = P.checkpoint_record_inputs(project, system, index, {})
        body = ("# Checkpoint\n\nUpdated: 2026-11-03.\nExecution state: idle.\nActive plan: none.\n"
                "Outcome: Keep owner decisions.\nVerified: Reviewed.\nRemaining: Wait.\nNext action: Wait.\n")
        report, _ = P.render_checkpoint(project, body, owners)
        state = project / ".agents/STATE.md"
        state.write_text(report)
        stale = self.parent / ("stale-" + version)
        shutil.copytree(project, stale)
        stale_state = stale / ".agents/STATE.md"
        stale_state.write_text(stale_state.read_text().replace("Reviewed.", "Different observations."))
        stale_bytes = stale_state.read_bytes()
        for root, expected in ((project, "CURRENT"), (stale, "STALE")):
            initial = file_hashes(root)
            self.assertEqual(run_cli("upgrade", "--target", str(root), "--dry-run").returncode, 0)
            self.assertEqual(file_hashes(root), initial)
            upgrade = run_cli("upgrade", "--target", str(root))
            self.assertEqual(upgrade.returncode, 0, upgrade.stderr)
            self.assertEqual(P.checkpoint_report(root)["checkpoint"], expected)
            updated = file_hashes(root)
            self.assertEqual(run_cli("upgrade", "--target", str(root)).returncode, 0)
            self.assertEqual(file_hashes(root), updated)
        self.assertTrue(state.read_text().startswith(body + "\n" + P.CHECKPOINT_RECEIPT_PREFIX))
        self.assertEqual(stale_state.read_bytes(), stale_bytes)
