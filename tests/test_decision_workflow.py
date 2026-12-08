"""Exercise durable decisions from the same command line a connected agent uses."""

import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from unittest import mock

from test_project_os import PROJECT_OS as P, SCRIPT, file_hashes, run_cli


class DecisionWorkflowTest(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name).resolve()
        self.assertEqual(run_cli("init", "--target", str(self.root), "--packs", "none").returncode, 0)
        initial = run_cli("brief", "--target", str(self.root), "--json")
        self.send(["checkpoint"], dict(outcome="Connected.", verified="Read the setup.", remaining="None.", next_action="Await work."), base=json.loads(initial.stdout)["base"])

    def brief(self, *extra):
        result = run_cli("brief", "--target", str(self.root), "--json", *extra)
        self.assertEqual(result.returncode, 0, result.stderr)
        return json.loads(result.stdout)

    def send(self, command, fields, *, base=None, options=(), code=0):
        if base is None:
            base = self.brief()["base"]
        result = subprocess.run([sys.executable, "-B", str(SCRIPT), *command, "--target", str(self.root),
                                 "--input", "-", "--expect-base", base, "--json", *options],
                                input=json.dumps(fields), text=True, capture_output=True)
        self.assertEqual(result.returncode, code, result.stderr + result.stdout)
        return json.loads(result.stdout) if code == 0 else result.stderr

    def record(self, fields, **opts):
        return self.send(["request", "record"], fields, **opts)

    def test_later_edit_recovers_the_reason_and_cancelled_alternative(self):
        words = "Аватары на диске пока не храним.\nПри выходе очищается только память."
        fields = dict(subject="avatar storage avatars.py", source_text=words, decision="Memory only until logout clears the disk.")
        before = file_hashes(self.root)
        base = self.brief()["base"]
        self.record(fields, base=base, options=["--dry-run"])
        self.assertEqual(file_hashes(self.root), before)
        ident = self.record(fields, base=base)["record"]
        saved = file_hashes(self.root)
        self.assertTrue(self.record(fields, base=base)["already_saved"])
        self.assertEqual(file_hashes(self.root), saved)
        self.record(dict(fields, source_text="A competing stale edit."), base=base, code=2)
        report = self.brief("--topic", "Аватары")
        self.assertEqual(report["history"]["matches"][0]["details"]["source_text"], words)
        self.assertEqual(self.brief("--topic", "billing")["history"]["matches"], [])
        self.assertEqual(file_hashes(self.root), saved)
        changed = self.record(dict(fields, replaces=ident, source_text="Logout now clears disk.", decision="Disk cache allowed."))["record"]
        matches = self.brief("--topic", "avatars.py")["history"]["matches"]
        self.assertEqual([(r["id"], r["status"]) for r in matches], [(changed, "current"), (ident, "superseded")])
        self.record(dict(fields, withdraws=changed, source_text="Drop this choice.", decision="Reconsider storage."))
        self.assertFalse(any(r["status"] == "current" for r in self.brief("--topic", "avatars")["history"]["matches"]))

    def test_long_decision_points_to_the_exact_record_before_acting(self):
        words = "Keep the staff roster as it is. " * 18 + "At the front door print booking numbers only."
        ident = self.record(dict(subject="roster", source_text=words, decision="Keep the roster."))["record"]
        row = self.brief("--topic", "front door")["history"]["matches"][0]
        self.assertEqual(row["read_full_record"]["fields"], ["source_text"])
        self.assertIn("before acting", row["read_full_record"]["instruction"])
        self.assertNotIn("front door", row["details"]["source_text"])
        registry = json.loads((self.root / row["path"]).read_text())
        source = next(item for item in P.decision_records(registry) if item["id"] == row["id"] == ident)
        self.assertEqual(source["source_text"], words)

    def test_old_artwork_terms_survive_fifty_mixed_records(self):
        def save(subject, words, **extra):
            return self.record(dict(subject=subject, source_text=words, decision=words, **extra))["record"]

        badge = save("cover badge artwork", "Print a version badge.")
        title = save("cover title", "Keep the original title.")
        middle = save("social preview", "Use evergreen imagery.", replaces=badge)
        # Same external write and commit checks as a chat, without spending model tokens.
        for i in range(15):
            old = save(f"feature {i}", f"Use layout {i}.")
            update = save(f"component {i}", f"Use spacing {i}.", replaces=old)
            save(f"review {i}", f"Drop spacing {i}.", withdraws=update)
        latest = save("release image", "Leave the image unnumbered.", replaces=middle,
                      reason="It must last across releases.")
        question = save("artwork badge placement", "Which corner?", question=True)
        self.assertEqual(len(self.brief()["recent_decisions"]), 5)
        history = self.brief("--topic", "artwork badge")["history"]
        self.assertEqual(history["decision_context"], "open_question")
        rows = {row["id"]: row for row in history["matches"]}
        self.assertEqual(rows[badge]["latest"], latest)
        self.assertEqual(rows[latest]["details"]["reason"], "It must last across releases.")
        self.assertIn(question, rows)
        self.assertEqual(self.brief("--topic", "cover title")["history"]["matches"][0]["id"], title)
        cancelled = self.brief("--topic", "feature 11")["history"]
        self.assertEqual(cancelled["matches"][0]["status"], "withdrawn")
        self.assertIsNone(cancelled["matches"][0]["details"]["reason"])
        self.assertLessEqual(len(cancelled["matches"]), 5)

    def test_topic_limit_keeps_the_decision_and_question_behind_its_summary(self):
        active = self.record(dict(subject="avatar", decision="Keep files in memory.", source_text="Memory only."))["record"]
        for i in range(6):
            self.record(dict(subject="avatar storage local", decision=f"Consider layout {i}.",
                             source_text=f"Maybe layout {i}.", discussion=True))
        topic = "avatar storage local"
        result = self.brief("--topic", topic)["history"]
        self.assertEqual(result["decision_context"], "recorded_decision")
        self.assertIn(active, [r["id"] for r in result["matches"]])
        question = self.record(dict(subject="avatar", decision="Which tablet layout?", source_text="Tablet?", question=True))["record"]
        result = self.brief("--topic", topic)["history"]
        ids = [r["id"] for r in result["matches"]]
        self.assertEqual(result["decision_context"], "open_question")
        self.assertLessEqual(len(ids), 5)
        self.assertIn(active, ids)
        self.assertIn(question, ids)

    def test_prior_read_bug_in_a_new_script_and_a_mechanical_edit(self):
        self.record(dict(subject="cover badge artwork", source_text="Use a release number on our artwork.",
                         decision="Print a version badge."))
        constraint = self.record(dict(subject="snapshot loader", source_text="У команды чтения появился __pycache__ рядом с модулем.",
                                      decision="Проверять дерево файлов после обычного запуска Python."))["record"]
        evidence = self.root / "reproduction.md"
        evidence.write_text("snapshot.py --help left a bytecode file in the plugin directory.")
        definition = self.root / "finding.json"
        check = "Run ordinary Python without -B and compare every path and file before and after."
        definition.write_text(json.dumps(dict(title="Loading a sibling wrote bytecode", status="confirmed",
            observation="Read-only Python command in the plugin", impact="A read created a file.",
            required_check=check, evidence=[evidence.name])))
        result = run_cli("finding", "record", "--target", str(self.root), "--input", str(definition))
        self.assertEqual(result.returncode, 0, result.stderr)
        stale = run_cli("brief", "--target", str(self.root), "--topic", "show_version.py")
        self.assertIsNone(json.loads(stale.stdout)["history"])
        self.send(["checkpoint"], dict(outcome="Recorded the issue.", verified="Reproduced.",
                  remaining="Keep the tree unchanged.", next_action="Verify the next reader."), base=json.loads(stale.stdout)["base"])
        for topic in ("show_version.py", "inspect_state.py", "read plugin version Python"):
            rows = self.brief("--topic", topic)["history"]["matches"]
            self.assertIn(constraint, [r["id"] for r in rows])
            finding = next(r for r in rows if r["kind"] == "finding")
            self.assertEqual((finding["status"], finding["details"]["required_check"], finding["details"]["evidence"]),
                             ("confirmed", check, [evidence.name]))
        for topic in ("show_version.py", "invoice_typo.py", "copy edit"):
            rows = self.brief("--topic", topic)["history"]["matches"]
            self.assertFalse(any(r["details"].get("subject") == "cover badge artwork" for r in rows))
            if topic != "show_version.py":
                self.assertEqual(rows, [])

    def test_discussion_question_and_settled_choice_are_distinct(self):
        idea = dict(subject="tile size", decision="Try a wider tile.", source_text="We could try wider tiles.")
        ident = self.record(dict(idea, discussion=True))["record"]
        self.assertEqual(self.brief("--topic", "tile")["history"]["decision_context"], "discussion_only")
        self.assertEqual(self.brief("--topic", "spelling")["history"]["decision_context"], "no_matching_decision")
        self.assertEqual(self.brief("--task")["route"], "bounded")
        self.record(dict(idea, discussion=True, withdraws=ident), code=2)
        choice = self.record(dict(idea, decision="Keep the current width.", source_text="Keep the width.", replaces=ident))["record"]
        self.assertEqual(self.brief("--topic", "tile size")["history"]["decision_context"], "recorded_decision")
        query = self.record(dict(idea, question=True, decision="Use wider tiles on tablets?", source_text="What about tablets?"))["record"]
        result = self.brief("--topic", "tile")["history"]
        self.assertEqual(result["decision_context"], "open_question")
        self.assertEqual({r["id"] for r in result["matches"] if r["status"] == "current"}, {choice})
        self.record(dict(idea, source_text="Same width on tablets.", decision="Keep tablet width.", replaces=query))
        self.assertEqual(self.brief("--topic", "tablets")["history"]["decision_context"], "recorded_decision")

    def test_reminders_survive_separate_sessions_and_finish_without_plans(self):
        words = "Directory first, reader docs only.\nДавай потом."
        before = file_hashes(self.root)
        fields = dict(later="Update installation.", source_text=words)
        base = self.brief("--task")["base"]
        self.record(fields, base=base, options=["--dry-run"])
        self.assertEqual(before, file_hashes(self.root))
        ident = self.record(fields, base=base)["record"]
        self.assertTrue(self.record(fields, base=base)["already_saved"])
        after = file_hashes(self.root)
        self.assertEqual({name for name in before.keys() | after.keys() if before.get(name) != after.get(name)},
                         {".agents/requests.json", ".agents/STATE.md"})
        other = self.record(dict(later="Review logout.", source_text="Check logout another day."))["record"]
        task = self.brief("--task")
        self.assertEqual(task["route"], "reminders")
        self.assertEqual(task["reminders"][0], dict(id=ident, subject=fields["later"], source_text=words))
        self.assertEqual(self.brief("--topic", "unrelated")["reminders"], task["reminders"])
        finish = dict(finished=ident, result="Checked Directory and the untouched GitHub alternative.")
        self.record(finish, base=base, code=2)
        self.record(finish, base=task["base"])
        self.assertTrue(self.record(finish, base=task["base"])["already_saved"])
        self.assertEqual([r["id"] for r in self.brief("--task")["reminders"]], [other])
        self.assertEqual(self.brief()["counts"]["plans"], 0)
        saved = self.brief()["recent_decisions"][0]
        self.assertEqual((saved["source_text"], saved["result"], saved["status"]), (words, finish["result"], "done"))
        self.record(dict(subject="logout", source_text="Cancel the logout task.", decision="Drop it.", withdraws=other))
        self.assertNotIn("reminders", self.brief("--task"))

    def test_reminder_cannot_change_an_active_gate(self):
        self.send(["plan", "open"], dict(source_text="Owner checks the phone.", outcome="Verify phone.",
                  condition="Owner verified.", target="phone", next_action="Wait for the owner."))
        before = self.brief()["active_plan"]
        ident = self.record(dict(later="Edit the guide.", source_text="Update the guide later."))["record"]
        self.assertEqual(self.brief("--task")["reminders"][0]["id"], ident)
        self.record(dict(finished=ident, result="Guide reviewed."))
        self.assertEqual(self.brief()["active_plan"], before)

    def test_finished_reminder_reconciles_idle_handoff_without_losing_other_obligations(self):
        ident = self.record(dict(later="Update the guide", source_text="Update the guide later."))["record"]
        other = self.record(dict(later="Review logout", source_text="Review logout later."))["record"]
        self.send(["checkpoint"], dict(outcome="Guide is pending.", verified="Reviewed the guide.",
                  remaining="The guide still needs editing. Security review remains pending.",
                  next_action="Update the guide when asked."))
        self.record(dict(finished=ident, result="Guide edited and checked."))
        task = self.brief("--task")
        handoff = task["handoff"]
        self.assertIn("Outcome: Finished reminder " + ident, handoff)
        self.assertIn("Verified: Guide edited and checked.", handoff)
        self.assertIn(other, handoff)
        self.assertNotIn("\nRemaining: The guide still needs editing.", handoff)
        self.assertNotIn("\nNext action: Update the guide when asked.", handoff)
        self.assertIn("Security review remains pending.", handoff)
        self.assertIn("Previous handoff", handoff)
        self.assertEqual(task["checkpoint"]["status"], "CURRENT")
        self.record(dict(finished=other, result="Logout reviewed.\nNext action: injected."))
        second = self.brief("--task")["handoff"]
        self.assertEqual(second.count("Previous handoff (historical"), 1)
        self.assertIn("Security review remains pending.", second)
        self.assertNotIn("\nNext action: injected.", second)
        self.assertIn("Verified: Logout reviewed. Next action: injected.", second)

    def test_start_deferred_work_reuses_original_checks_and_can_finish(self):
        fields = dict(source_text="Leave the export for later.", outcome="Export open tickets in input order.",
                      condition="Exclude closed tickets and preserve input order.", target="tickets.py",
                      next_action="Implement the export when asked.")
        self.send(["plan", "open"], fields, options=("--later",))
        by_filename = self.brief("--topic", "tickets.py")
        self.assertEqual(by_filename["scheduled_work"]["plans"][0]["outcome"], fields["outcome"])
        scheduled = self.brief("--task")
        self.assertEqual(scheduled["route"], "scheduled")
        self.assertEqual(scheduled["plan_id"], "001")
        self.assertEqual(scheduled["request"]["source_text"], fields["source_text"])
        self.assertEqual(scheduled["gates"][0]["condition"], fields["condition"])
        self.assertEqual(scheduled["context"], (self.root / ".agents/CONTEXT.md").read_text())
        base = scheduled["base"]
        start = ("plan", "start", "--target", str(self.root), "--id", "001", "--expect-base", base)
        before = file_hashes(self.root)
        self.assertEqual(run_cli(*start, "--dry-run").returncode, 0)
        self.assertEqual(file_hashes(self.root), before)
        result = run_cli(*start)
        self.assertEqual(result.returncode, 0, result.stderr)
        after = file_hashes(self.root)
        self.assertEqual({path for path in before if before[path] != after[path]},
                         {".agents/plans/index.json", ".agents/STATE.md"})
        report = self.brief()
        started = json.loads(result.stdout)
        self.assertEqual(started["base"], report["base"])
        self.assertEqual(started["pending_gates"], report["active_plan"]["pending_gates"])
        self.assertEqual(report["active_plan"]["pending_gates"][0]["condition"], fields["condition"])
        self.assertEqual(report["checkpoint"]["status"], "CURRENT")
        self.assertNotEqual(run_cli(*start).returncode, 0)
        self.assertEqual(file_hashes(self.root), after)
        (self.root/"result.md").write_text("Open tickets 8 and 3 exported in order. Closed ticket 4 excluded.")
        self.record(dict(source_text="Ship the export now.", checks=[dict(action="verify", check="acceptance", evidence="result.md")]))
        self.assertEqual(self.brief()["active_plan"]["readiness"], "READY")
        checkpoint = self.root/"finished.md"
        checkpoint.write_text("Execution state: idle.\nActive plan: none.\n")
        result = run_cli("plan", "complete", "--target", str(self.root), "--id", "001", "--checkpoint", str(checkpoint),
                         "--expect-base", self.brief()["base"])
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIsNone(self.brief()["active_plan"])
        reminder = self.record(dict(later="Update the guide", source_text="Update the guide later."))["record"]
        self.record(dict(finished=reminder, result="Guide checked."))
        receipt = P.checkpoint_report(self.root)
        self.assertEqual(receipt["checkpoint"], "CURRENT")
        self.assertEqual(receipt["receipt"]["completed_plan"], "001")

    def test_scheduled_shortcut_respects_custom_workflow_and_competing_tasks(self):
        fields = dict(source_text="Directory 2.2.4, давай потом.", outcome="Update installation.",
                      condition="Directory first.", target="README", next_action="When asked.")
        self.send(["plan", "open"], fields, options=("--later",))
        workflow = self.root / ".agents/WORKFLOW.md"
        original = workflow.read_bytes()
        workflow.write_bytes(original + b"\nOwner has additional instructions.\n")
        diagnostics = []
        for options in (("--task",), ()):
            result = run_cli("brief", "--target", str(self.root), "--json", *options)
            diagnostics.append(json.loads(result.stdout))
        self.assertEqual(diagnostics[0], diagnostics[1])
        self.assertNotIn("route", diagnostics[0])
        workflow.write_bytes(original)
        self.send(["plan", "open"], dict(fields, source_text="Also revisit packaging.", outcome="Review packaging."),
                  options=("--later",))
        self.assertEqual(self.brief("--task"), self.brief())

    def test_start_cannot_displace_active_work(self):
        fields = dict(source_text="Check the phone first.", outcome="Check the phone.", condition="Owner checked.",
                      target="phone", next_action="Wait for the owner.")
        self.send(["plan", "open"], fields)
        self.send(["plan", "open"], dict(fields, source_text="Export after that."), options=("--later",))
        base = self.brief()["base"]
        before = file_hashes(self.root)
        result = run_cli("plan", "start", "--target", str(self.root), "--expect-base", base, "--id", "002")
        self.assertNotEqual(result.returncode, 0)
        self.assertEqual(before, file_hashes(self.root))

    def test_question_does_not_change_an_existing_choice(self):
        question = self.record(dict(subject="image resize", decision="Which image size did the owner mean?",
                                    source_text="Do the other one.", question=True))["record"]
        self.assertEqual(self.brief("--task")["open_questions"][0]["id"], question)
        self.record(dict(subject="image resize", decision="Use the smaller image.", source_text="The small one.", replaces=question))
        self.assertEqual(self.brief()["open_questions"], [])

    def test_recall_uses_observed_bugs_only_after_a_current_handoff(self):
        path = self.root / ".agents/evidence/avatars.md"
        path.write_text("Logout retained the old avatar. Switch accounts and check.")
        definition = self.root.parent / (self.root.name + "-finding.json")
        self.addCleanup(definition.unlink, missing_ok=True)
        definition.write_text(json.dumps(dict(title="An avatar survived logout", status="confirmed",
            impact="Account switch can show the wrong face.", evidence=[".agents/evidence/avatars.md"],
            required_check="Switch accounts and inspect the first avatar.")))
        result = run_cli("finding", "record", "--target", str(self.root), "--input", str(definition))
        self.assertEqual(result.returncode, 0, result.stderr)
        stale = run_cli("brief", "--target", str(self.root), "--topic", "avatar")
        self.assertEqual(stale.returncode, 1)
        self.assertIsNone(json.loads(stale.stdout)["history"])
        self.send(["checkpoint"], dict(outcome="Recorded the issue.", verified="Reproduced.", remaining="Repair.", next_action="Fix logout."),
                  base=json.loads(stale.stdout)["base"])
        found = self.brief("--topic", "avatar")["history"]["matches"][0]
        self.assertEqual(found["kind"], "finding")
        self.assertIn("Switch accounts", found["details"]["required_check"])
        self.assertEqual(self.brief("--topic", "invoice")["history"]["matches"], [])

    def test_failed_post_write_validation_restores_every_file(self):
        base = self.brief()["base"]
        before = file_hashes(self.root)
        with mock.patch.object(P, "brief_report", return_value={"integrity": "FAIL"}):
            with self.assertRaisesRegex(P.ProjectOSError, "current handoff"):
                P.record_decision(self.root, dict(subject="billing", decision="Keep the original currency.",
                                  source_text="Keep the currency."), base, False)
        self.assertEqual(file_hashes(self.root), before)
        self.assertEqual(self.brief()["checkpoint"]["status"], "CURRENT")

    def test_partial_withdrawal_deferral_and_owner_review_survive_cold_read(self):
        plan = dict(source_text="I'll check the phone.", outcome="Release the change.", condition="The owner checked the phone.",
                    target="owner phone", next_action="Wait for the owner.")
        self.send(["plan", "open"], plan)
        checks = [dict(action="add", condition=f"Client {i} checked.", target=f"client {i}", next_action=f"Check client {i}.")
                  for i in range(1, 23)]
        request = self.record(dict(source_text="Check all 22 clients.", checks=checks))["record"]
        before = self.brief()
        seventh = next(g["id"] for g in before["active_plan"]["pending_gates"] if g["target"] == "client 7")
        wording = "Drop client 7 only."
        fields = dict(source_text=wording, checks=[dict(action="withdraw", check=seventh)])
        frozen = file_hashes(self.root)
        self.record(dict(fields, checks=fields["checks"] + [dict(action="withdraw", check="missing")]), code=2)
        self.assertEqual(file_hashes(self.root), frozen)
        self.record(fields)
        self.send(["plan", "open"], dict(plan, source_text="Benchmark after the current result.", outcome="Benchmark startup."), options=["--later"])
        result = self.brief()
        self.assertEqual(result["checkpoint"]["status"], "CURRENT")
        self.assertEqual(result["other_plans"][0]["status"], "planned")
        gates = [g["target"] for g in result["active_plan"]["pending_gates"]]
        self.assertEqual(set(gates), {"owner phone"} | {f"client {i}" for i in range(1, 23) if i != 7})
        original = next(r for r in result["unresolved_requests"] if r["id"] == request)
        self.assertEqual((original["source_text"], original["decision"], len(original["gate_ids"])), ("Check all 22 clients.", wording, 21))
        self.assertEqual(result["active_plan"]["readiness"], "NOT_READY")
        self.record(dict(source_text="I checked the phone.", checks=[dict(action="verify", check="acceptance", evidence="absent.md")]), code=2)
        (self.root/"device.md").write_text("Owner confirmed the phone check.")
        self.record(dict(source_text="I checked the phone.", checks=[dict(action="verify", check="acceptance", evidence="device.md")]))
        self.assertEqual(self.brief()["active_plan"]["gate_counts"]["verified"], 1)
        self.record(dict(source_text="Now test the phone offline.", checks=[dict(action="revise", check="acceptance",
                         condition="The owner tried offline.", target="owner phone", next_action="Wait for offline check.")]))
        self.assertEqual(self.brief()["active_plan"]["gate_counts"]["verified"], 0)
