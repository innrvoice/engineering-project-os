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

    def test_request_help_and_list_show_the_existing_decision_history(self):
        help_text = run_cli("request", "--help")
        self.assertEqual(help_text.returncode, 0, help_text.stderr)
        self.assertIn("plan open", help_text.stdout)
        original = self.brief()["base"]
        self.assertEqual(self.save(original).returncode, 0)
        path = self.root / ".agents/requests.json"
        registry = json.loads(path.read_text())
        history = dict(id="R-001", source_text="Try this on my tablet.", recorded_on="2026-01-01",
                       interpretation="Check the tablet.", status="withdrawn", relation="independent",
                       origin_plan=None, target_plan=None, gate_ids=[], decision="Skip the tablet.")
        registry.update(requests=[history], next_id=2)
        write_json(path, registry)
        args = ("request", "list", "--target", str(self.root), "--json")
        stale = run_cli(*args)
        self.assertEqual(stale.returncode, 1, stale.stderr)
        self.assertEqual(json.loads(stale.stdout)["requests"], [history])
        self.assertEqual(self.save(self.brief()["base"]).returncode, 0)
        before = file_hashes(self.root)
        output = run_cli(*args)
        self.assertEqual(output.returncode, 0, output.stdout + output.stderr)
        report = json.loads(output.stdout)
        self.assertEqual((report["checkpoint"], report["base"], report["requests"]), ("CURRENT", self.brief()["base"], [history]))
        self.assertNotIn("active_plan", report)
        self.assertEqual(file_hashes(self.root), before)
        path.write_text("invalid")
        broken = run_cli(*args)
        self.assertEqual(broken.returncode, 1)
        self.assertIsNone(json.loads(broken.stdout)["requests"])

    def test_connected_workflow_contains_an_executable_short_save_example(self):
        workflow = (self.root / ".agents/WORKFLOW.md").read_text()
        example = re.search(r"""checkpoint --target "\$repo" --input - --expect-base "\$base" --json <<'JSON'\n(.*)\nJSON""", workflow)
        self.assertIsNotNone(example)
        result = self.save(self.brief()["base"], json.loads(example.group(1)))
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(json.loads(result.stdout)["checkpoint"], "CURRENT")

    def test_open_plan_routes_the_original_request_and_recovers_pending_acceptance(self):
        self.assertEqual(self.save(self.brief()["base"]).returncode, 0)
        before = file_hashes(self.root)
        source = "Look at the guide today.\nI will check it on my phone before release."
        fields = {"source_text": source, "outcome": "Prepare the guide for release.", "condition": "The owner has checked the guide on the phone.", "target": "owner's phone", "next_action": "Wait for the owner to try the guide."}
        args = [sys.executable, "-B", str(SCRIPT), "plan", "open", "--target", str(self.root), "--input", "-", "--expect-base", self.brief()["base"]]

        def invoke(*extra):
            return subprocess.run([*args, *extra], input=json.dumps(fields), text=True, capture_output=True)

        preview = invoke("--dry-run")
        self.assertEqual(preview.returncode, 0, preview.stderr)
        self.assertEqual(file_hashes(self.root), before)
        with ThreadPoolExecutor(max_workers=2) as pool:
            writers = [pool.submit(invoke) for _ in range(2)]
            results = [writer.result() for writer in writers]
        self.assertEqual(sorted(r.returncode for r in results), [0, 2], [r.stderr for r in results])
        saved = self.brief()
        self.assertEqual(saved["checkpoint"]["status"], "CURRENT")
        self.assertEqual(saved["execution_state"], "running")
        self.assertEqual(saved["active_plan"]["readiness"], "NOT_READY")
        gate, = saved["active_plan"]["pending_gates"]
        self.assertEqual((gate["condition"], gate["target"], gate["next_action"]), (fields["condition"], fields["target"], fields["next_action"]))
        request, = saved["unresolved_requests"]
        self.assertEqual((request["source_text"], request["target_plan"], request["gate_ids"]), (source, saved["active_plan"]["id"], [gate["id"]]))
        self.assertEqual(request["status"], "integrated")
        frozen = file_hashes(self.root)
        args[-1] = saved["base"]
        self.assertNotEqual(invoke().returncode, 0)
        self.assertEqual(file_hashes(self.root), frozen)

        fields.update(source_text="Time the startup after this. Leave it for now.", outcome="Measure startup time.",
                      condition="The startup time has been measured.", target="local start", next_action="After the phone check, time startup.")
        old_handoff = self.state.read_bytes().split(b"<!-- project-os-checkpoint:", 1)[0]
        deferred = invoke("--later", "--json")
        self.assertEqual(deferred.returncode, 0, deferred.stderr)
        seen = self.brief()
        self.assertEqual((seen["integrity"], seen["checkpoint"]["status"]), ("PASS", "CURRENT"))
        self.assertEqual(seen["active_plan"], saved["active_plan"])
        self.assertEqual(seen["unresolved_requests"][0], saved["unresolved_requests"][0])
        self.assertEqual(self.state.read_bytes().split(b"<!-- project-os-checkpoint:", 1)[0], old_handoff)
        successor, = seen["other_plans"]
        self.assertEqual((successor["status"], successor["outcome"]), ("planned", fields["outcome"]))
        record = seen["unresolved_requests"][-1]
        self.assertEqual((record["source_text"], record["relation"], record["origin_plan"], record["target_plan"]), (fields["source_text"], "independent", "001", successor["id"]))
        future, = json.loads((self.root / successor["contract_path"]).read_text())["gates"]
        self.assertEqual(record["gate_ids"], [future["id"]])
        self.assertEqual(future["status"], "pending")

    def test_open_plan_example_routes_a_captured_request_and_preserves_an_occupied_path(self):
        workflow = (self.root / ".agents/WORKFLOW.md").read_text()
        example = re.search(r"""plan open --target "\$repo" --expect-base "\$base" --input - <<'JSON'\n(.*)\nJSON""", workflow)
        self.assertIsNotNone(example)
        fields = json.loads(example.group(1))
        path = self.root / ".agents/requests.json"
        request = dict(id="R-001", source_text=fields["source_text"], recorded_on="2026-01-03",
                       interpretation="Review needed.", status="captured", relation="independent",
                       origin_plan=None, target_plan=None, gate_ids=[], decision="", owner_note="Keep.")
        write_json(path, dict(schema_version=1, next_id=2, requests=[request]))
        self.assertEqual(self.save(self.brief()["base"]).returncode, 0)
        args = [sys.executable, "-B", str(SCRIPT), "plan", "open", "--target", str(self.root), "--input", "-", "--expect-base", self.brief()["base"]]
        occupied = self.root / ".agents/plans/001-contract.json"
        occupied.write_text("Owner content\n")
        before = file_hashes(self.root)
        refused = subprocess.run(args, input=json.dumps(fields), text=True, capture_output=True)
        self.assertEqual(refused.returncode, 2)
        self.assertIn("occupied", refused.stderr)
        self.assertEqual(file_hashes(self.root), before)
        occupied.unlink()
        applied = subprocess.run(args, input=json.dumps(fields), text=True, capture_output=True)
        self.assertEqual(applied.returncode, 0, applied.stderr)
        saved = json.loads(path.read_text())
        record, = saved["requests"]
        self.assertEqual(saved["next_id"], 2)
        self.assertEqual((record["recorded_on"], record["owner_note"], record["source_text"]), ("2026-01-03", "Keep.", fields["source_text"]))
        self.assertEqual((record["status"], record["target_plan"]), ("integrated", "001"))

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
        self.assertEqual(reconciled["checkpoint"]["changed_inputs"], [".agents/findings/findings.json"])
        self.assertEqual(reconciled["checkpoint"]["previous_base"], cached)
        saved = self.save(reconciled["base"], dict(SIDE_TASK, outcome="Reconciled the link and F-001."))
        self.assertEqual(saved.returncode, 0, saved.stderr)
        self.assertEqual(json.loads(saved.stdout)["checkpoint"], "CURRENT")
        self.assertIn("F-001", self.state.read_text())

    def test_one_post_write_brief_covers_both_edited_records_and_one_guarded_save(self):
        self.assertEqual(self.save(self.brief()["base"]).returncode, 0)
        original = self.brief()
        edits = [".agents/plans/index.json", ".agents/requests.json"]
        for name in edits:
            path = self.root / name
            path.write_bytes(path.read_bytes() + b"\n")
        before = file_hashes(self.root)
        result = run_cli("brief", "--target", str(self.root), "--json")
        report = json.loads(result.stdout)
        self.assertEqual(result.returncode, 1)
        self.assertEqual((report["structure"], report["integrity"], report["checkpoint"]["status"]), ("PASS", "FAIL", "STALE"))
        self.assertEqual(report["checkpoint"]["changed_inputs"], edits)
        self.assertEqual(report["checkpoint"]["previous_base"], original["base"])
        self.assertNotEqual(report["base"], original["base"])
        self.assertEqual(file_hashes(self.root), before)
        saved = self.save(report["base"])
        self.assertEqual(json.loads(saved.stdout)["checkpoint"], "CURRENT")
        self.assertNotIn("changed_inputs", self.brief()["checkpoint"])

    def test_after_edit_returns_only_the_observed_changes_for_the_writers_base(self):
        self.assertEqual(self.save(self.brief()["base"]).returncode, 0)
        original = self.brief()["base"]

        def inspect(base):
            reply = run_cli("brief", "--target", str(self.root), "--after-edit", base)
            self.assertTrue(reply.stdout, reply.stderr)
            return reply.returncode, json.loads(reply.stdout)

        status, clean = inspect(original)
        self.assertEqual((status, clean["checkpoint"], clean["changed_inputs"], clean["base"]), (0, "CURRENT", [], original))
        paths = [".agents/plans/index.json", ".agents/requests.json"]
        for name in paths:
            file = self.root / name
            file.write_bytes(file.read_bytes() + b"\n")
        before = file_hashes(self.root)
        full = self.brief()
        status, changed = inspect(original)
        self.assertEqual(status, 0)
        self.assertEqual(changed, {"checkpoint": "STALE", "changed_inputs": paths, "base": full["base"]})
        status, wrong = inspect(full["base"])
        self.assertEqual(status, 1)
        self.assertIsNone(wrong["base"])
        self.assertTrue(wrong["errors"])
        self.assertEqual(file_hashes(self.root), before)
        self.assertEqual(self.save(changed["base"]).returncode, 0)
        self.assertEqual(inspect(original)[0], 1)
        (self.root / paths[1]).write_text("invalid")
        status, broken = inspect(original)
        self.assertEqual((status, broken["base"], broken["checkpoint"]), (1, None, "UNAVAILABLE"))
        self.assertTrue(broken["errors"])

    def test_a_saved_brief_supplies_the_exact_base_for_one_edit_and_save(self):
        self.assertEqual(self.save(self.brief()["base"]).returncode, 0)
        before = self.parent / "starting brief.json"
        before.write_text(run_cli("brief", "--target", str(self.root), "--json").stdout)
        requests = self.root / ".agents/requests.json"
        requests.write_bytes(requests.read_bytes() + b"\n")
        after = self.parent / "edited brief.json"
        inspection = run_cli("brief", "--target", str(self.root), "--after-edit", "@" + str(before))
        self.assertEqual(inspection.returncode, 0, inspection.stdout + inspection.stderr)
        after.write_text(inspection.stdout)
        read = json.loads(after.read_text())
        self.assertEqual(read["changed_inputs"], [".agents/requests.json"])
        saved = self.save("@" + str(after))
        self.assertEqual(saved.returncode, 0, saved.stderr)
        self.assertNotEqual(self.save("@" + str(after)).returncode, 0)
        for blob in ("not JSON", "{}", '{"base": null}'):
            after.write_text(blob)
            frozen = file_hashes(self.root)
            self.assertNotEqual(self.save("@" + str(after)).returncode, 0)
            self.assertEqual(file_hashes(self.root), frozen)

    def test_save_base_keeps_only_the_exact_token_in_the_host_scratch_directory(self):
        self.assertEqual(self.save(self.brief()["base"]).returncode, 0)
        work = Path(tempfile.gettempdir()).resolve()

        def inspect(*extra):
            r = subprocess.run([sys.executable, "-B", str(SCRIPT), "brief", "--target", str(self.root),
                                "--save-base", *extra], capture_output=True, text=True)
            self.assertEqual(r.returncode, 0, r.stderr or r.stdout)
            return json.loads(r.stdout)

        original = inspect()
        old_ref = original["base_ref"]
        token_path = Path(old_ref[1:])
        self.assertEqual(token_path.parent.resolve(), work)
        self.assertEqual(token_path.stat().st_mode & 0o777, 0o600)
        self.assertEqual(json.loads(token_path.read_text())["base"], original["base"])
        requests = self.root / ".agents/requests.json"
        requests.write_bytes(requests.read_bytes() + b"\n")
        newer = inspect("--after-edit", old_ref)
        self.assertEqual(newer["changed_inputs"], [".agents/requests.json"])
        self.assertFalse(token_path.exists())
        self.assertNotEqual(old_ref, newer["base_ref"])
        self.assertNotEqual(self.save(old_ref).returncode, 0)
        self.assertEqual(self.save(newer["base_ref"], SIDE_TASK, "--dry-run").returncode, 0)
        self.assertTrue(Path(newer["base_ref"][1:]).exists())
        self.assertEqual(self.save(newer["base_ref"]).returncode, 0)
        self.assertFalse(Path(newer["base_ref"][1:]).exists())

    def test_changed_context_and_late_writer_remain_visible(self):
        self.assertEqual(self.save(self.brief()["base"]).returncode, 0)
        original = self.brief()["base"]
        requests = self.root / ".agents/requests.json"
        requests.write_bytes(requests.read_bytes() + b"\n")
        context = self.root / ".agents/CONTEXT.md"
        context.write_bytes(context.read_bytes() + b"\nAnother chat changed the target.\n")
        report = self.brief()
        self.assertNotEqual(report["checkpoint"]["previous_base"], original)
        changed = run_cli("brief", "--target", str(self.root), "--after-edit", original)
        self.assertEqual((changed.returncode, json.loads(changed.stdout)["base"]), (1, None))
        requests.write_bytes(requests.read_bytes() + b"\n")
        before = file_hashes(self.root)
        self.assertIn("base changed", self.save(report["base"]).stderr)
        self.assertEqual(file_hashes(self.root), before)

    def test_damaged_receipt_or_body_never_identifies_a_previous_base(self):
        self.assertEqual(self.save(self.brief()["base"]).returncode, 0)
        requests = self.root / ".agents/requests.json"
        requests.write_bytes(requests.read_bytes() + b"\n")
        original = self.state.read_text()
        body, receipt_text = original.split(P.CHECKPOINT_RECEIPT_PREFIX)
        receipt = json.loads(receipt_text.removesuffix(" -->\n"))
        inputs = receipt["inputs"]
        for damaged in (dict(receipt, inputs=None), dict(receipt, inputs=inputs[1:]),
                        dict(receipt, inputs=[dict(inputs[0], path="../outside"), *inputs[1:]]),
                        dict(receipt, inputs=[dict(inputs[0], sha256="broken"), *inputs[1:]]),
                        dict(receipt, schema_version=2), dict(receipt, body_sha256="sha256:" + "0" * 64)):
            with self.subTest(damaged=damaged):
                self.state.write_text(body + P.CHECKPOINT_RECEIPT_PREFIX + json.dumps(damaged) + " -->\n")
                report = self.brief()["checkpoint"]
                self.assertEqual(report["status"], "STALE")
                self.assertNotIn("previous_base", report)
                self.assertNotIn("changed_inputs", report)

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
