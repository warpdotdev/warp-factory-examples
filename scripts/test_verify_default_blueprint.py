#!/usr/bin/env python3
"""Regression tests for verify_default_blueprint.py.

Run with:
    python3 scripts/test_verify_default_blueprint.py -v

Exercises the script as a subprocess against throwaway git repositories built
as offline fixtures, with no network access and no real warp-server checkout.
"""
from __future__ import annotations

import stat
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import verify_default_blueprint as vdb  # noqa: E402

SCRIPT = Path(__file__).resolve().parent / "verify_default_blueprint.py"


def make_seeds_go(foreman_model: str = "gpt-6-1-sol-high") -> str:
    return f'''package defaults

const (
\tforemanSeedModel   = "{foreman_model}"
\ttriageSeedModel    = "gpt-6-1-sol-low"
\timplementSeedModel = "gpt-6-1-sol-high"
)
'''


BLUEPRINT_GO = '''package defaults

const (
\tblueprintResearchStage  = "research"
\tblueprintWorkStage      = "work"
\tblueprintTriageStage    = "triage"
\tblueprintSpecStage      = "spec"
\tblueprintImplementStage = "implement"
\tblueprintReviewStage    = "review"
)

func SeedBlueprintRoster() []BlueprintSeedWorker {
\treturn []BlueprintSeedWorker{
\t\t{
\t\t\tSeedAgent: SeedAgent{
\t\t\t\tName:        "X Foreman",
\t\t\t\tRole:        enums.ForemanAgentType,
\t\t\t\tDescription: "Foreman description.",
\t\t\t\tModel:       foremanSeedModel,
\t\t\t\tPrompt:      foremanPrompt,
\t\t\t},
\t\t\tKey:       BlueprintForeman,
\t\t},
\t\t{
\t\t\tSeedAgent: SeedAgent{
\t\t\t\tName:        "X Task-Worker",
\t\t\t\tRole:        enums.CustomAgentType,
\t\t\t\tDescription: "Task worker description.",
\t\t\t\tModel:       implementSeedModel,
\t\t\t\tPrompt:      workerPrompt,
\t\t\t},
\t\t\tKey:       BlueprintWorker,
\t\t},
\t\t{
\t\t\tSeedAgent: SeedAgent{
\t\t\t\tName:        "X Researcher",
\t\t\t\tRole:        enums.CustomAgentType,
\t\t\t\tDescription: "Researcher description.",
\t\t\t\tModel:       triageSeedModel,
\t\t\t\tPrompt:      researcherPrompt,
\t\t\t},
\t\t\tKey:       BlueprintResearcher,
\t\t},
\t}
}

const (
\tblueprintScopingAnswers           = "User answers."
\tblueprintDirectEntryScopingWhen   = "Direct entry open ask."
\tblueprintDirectEntryScopingPrompt = "Send asks."
)

func SeedBlueprint(names map[BlueprintWorkerKey]string) *factoryfile.BlueprintSpec {
\treturn &factoryfile.BlueprintSpec{
\t\tProfile: foreman,
\t\tStart: []factoryfile.BlueprintEdge{
\t\t\t{Stage: blueprintResearchStage, When: "Bounded question."},
\t\t\t{Stage: blueprintWorkStage, When: "Change request. Default."},
\t\t},
\t\tStages: []factoryfile.BlueprintStage{
\t\t\t{
\t\t\t\tName:        blueprintResearchStage,
\t\t\t\tDescription: "Find answers.",
\t\t\t\tProfile:     researcher,
\t\t\t\tInputs: blueprintContract(
\t\t\t\t\t"question: Exact question.",
\t\t\t\t),
\t\t\t\tOutputs: blueprintContract(
\t\t\t\t\t"outcome: answered or needs_worker.",
\t\t\t\t),
\t\t\t\tPrompt: blueprintResearchStagePrompt,
\t\t\t\tTo: []factoryfile.BlueprintEdge{
\t\t\t\t\t{Stage: blueprintWorkStage, When: "Needs worker."},
\t\t\t\t\t{Stage: factoryfile.BlueprintEndStage, When: "Answered."},
\t\t\t\t},
\t\t\t},
\t\t\t{
\t\t\t\tName:        blueprintWorkStage,
\t\t\t\tDescription: "Carry out work.",
\t\t\t\tProfile:     worker,
\t\t\t\tInputs:      "request: User request.",
\t\t\t\tOutputs:     "result: pr_delivered.",
\t\t\t\tStart: []factoryfile.BlueprintEdge{
\t\t\t\t\t{Stage: blueprintTriageStage, When: "Default."},
\t\t\t\t},
\t\t\t\tStages: []factoryfile.BlueprintStage{
\t\t\t\t\t{
\t\t\t\t\t\tName:        blueprintTriageStage,
\t\t\t\t\t\tDescription: "Triage.",
\t\t\t\t\t\tProfile:     worker,
\t\t\t\t\t\tOutputs:     "goal: change.",
\t\t\t\t\t\tPrompt:      blueprintTriageStagePrompt,
\t\t\t\t\t\tLoopIns: []factoryfile.BlueprintLoopIn{{
\t\t\t\t\t\t\tName:    "scoping",
\t\t\t\t\t\t\tWhen:    "Goal unclear.",
\t\t\t\t\t\t\tPrompt:  "Ask once.",
\t\t\t\t\t\t\tOutputs: blueprintScopingAnswers,
\t\t\t\t\t\t}},
\t\t\t\t\t\tTo: []factoryfile.BlueprintEdge{
\t\t\t\t\t\t\t{Stage: blueprintSpecStage, When: "Needs spec."},
\t\t\t\t\t\t\t{Stage: blueprintImplementStage, When: "Ready."},
\t\t\t\t\t\t},
\t\t\t\t\t},
\t\t\t\t\t{
\t\t\t\t\t\tName:        blueprintSpecStage,
\t\t\t\t\t\tDescription: "Spec.",
\t\t\t\t\t\tProfile:     worker,
\t\t\t\t\t\tInputs:      "contract: Findings.",
\t\t\t\t\t\tOutputs:     "spec_pr: Draft PR.",
\t\t\t\t\t\tPrompt:      blueprintSpecStagePrompt,
\t\t\t\t\t\tLoopIns: []factoryfile.BlueprintLoopIn{
\t\t\t\t\t\t\tdirectEntryScoping,
\t\t\t\t\t\t\t{
\t\t\t\t\t\t\t\tName:    "approval",
\t\t\t\t\t\t\t\tWhen:    "Spec committed.",
\t\t\t\t\t\t\t\tPrompt:  "Ask approval.",
\t\t\t\t\t\t\t\tOutputs: "approved or declined.",
\t\t\t\t\t\t\t},
\t\t\t\t\t\t},
\t\t\t\t\t\tTo: []factoryfile.BlueprintEdge{
\t\t\t\t\t\t\t{Stage: blueprintImplementStage, When: "Approved."},
\t\t\t\t\t\t},
\t\t\t\t\t},
\t\t\t\t\t{
\t\t\t\t\t\tName:        blueprintImplementStage,
\t\t\t\t\t\tDescription: "Implement.",
\t\t\t\t\t\tProfile:     worker,
\t\t\t\t\t\tInputs:      "authorization: Approved.",
\t\t\t\t\t\tOutputs:     "change: PR.",
\t\t\t\t\t\tPrompt:      blueprintImplementStagePrompt,
\t\t\t\t\t\tLoopIns:     []factoryfile.BlueprintLoopIn{directEntryScoping},
\t\t\t\t\t\tTo: []factoryfile.BlueprintEdge{
\t\t\t\t\t\t\t{Stage: blueprintReviewStage, When: "Review."},
\t\t\t\t\t\t},
\t\t\t\t\t},
\t\t\t\t\t{
\t\t\t\t\t\tName:        blueprintReviewStage,
\t\t\t\t\t\tDescription: "Review.",
\t\t\t\t\t\tProfile:     worker,
\t\t\t\t\t\tOutputs:     "verdict: accepted.",
\t\t\t\t\t\tPrompt:      blueprintReviewStagePrompt,
\t\t\t\t\t\tTo: []factoryfile.BlueprintEdge{
\t\t\t\t\t\t\t{Stage: factoryfile.BlueprintEndStage, When: "Accepted."},
\t\t\t\t\t\t},
\t\t\t\t\t},
\t\t\t\t},
\t\t\t\tLoopIns: []factoryfile.BlueprintLoopIn{{
\t\t\t\t\tName:    "handoff",
\t\t\t\t\tWhen:    "PR delivered.",
\t\t\t\t\tPrompt:  "Present PR.",
\t\t\t\t\tOutputs: "merged or closed.",
\t\t\t\t}},
\t\t\t\tTo: []factoryfile.BlueprintEdge{
\t\t\t\t\t{Stage: factoryfile.BlueprintEndStage, When: "Merged."},
\t\t\t\t},
\t\t\t},
\t\t},
\t}
}
'''


SCORERS_GO = '''package defaults

const (
\tefficiencyScorerName     = "Efficiency"
\ttaskComplianceScorerName = "Task Compliance"
)

func SeedScorers() []SeedScorer {
\treturn []SeedScorer{
\t\t{
\t\t\tName:        "Code Quality",
\t\t\tDescription: "Code quality desc.",
\t\t\tLabels: []factoryfile.ScoreLabelSpec{
\t\t\t\t{Value: "approve", Description: "Good.", Score: 1},
\t\t\t},
\t\t\tThreshold:       0.5,
\t\t\tSamplingRate:    "10",
\t\t\tSelfImprovement: true,
\t\t},
\t\t{
\t\t\tName:        efficiencyScorerName,
\t\t\tDescription: "Efficiency desc.",
\t\t\tLabels: []factoryfile.ScoreLabelSpec{
\t\t\t\t{Value: "highly_efficient", Description: "Direct.", Score: 1},
\t\t\t},
\t\t\tThreshold:       0.5,
\t\t\tSamplingRate:    "10",
\t\t\tSelfImprovement: true,
\t\t},
\t\t{
\t\t\tName:        taskComplianceScorerName,
\t\t\tDescription: "Task compliance desc.",
\t\t\tLabels: []factoryfile.ScoreLabelSpec{
\t\t\t\t{Value: "fully_compliant", Description: "Done.", Score: 1},
\t\t\t},
\t\t\tThreshold:       0.5,
\t\t\tSamplingRate:    "10",
\t\t\tSelfImprovement: true,
\t\t},
\t\t{
\t\t\tName:        "Procedure Compliance",
\t\t\tDescription: "Procedure desc.",
\t\t\tLabels: []factoryfile.ScoreLabelSpec{
\t\t\t\t{Value: "fully_compliant", Description: "Followed.", Score: 1},
\t\t\t},
\t\t\tThreshold:       0.5,
\t\t\tSamplingRate:    "10",
\t\t\tSelfImprovement: true,
\t\t},
\t\t{
\t\t\tName:        "Verbosity",
\t\t\tDescription: "Verbosity desc.",
\t\t\tLabels: []factoryfile.ScoreLabelSpec{
\t\t\t\t{Value: "proportionate", Description: "Proportional.", Score: 1},
\t\t\t},
\t\t\tThreshold:       0.5,
\t\t\tSamplingRate:    "10",
\t\t\tSelfImprovement: true,
\t\t},
\t}
}

func SeedBlueprintScorers() []SeedScorer {
\treturn []SeedScorer{
\t\t{
\t\t\tName:        "Stage Transition Compliance",
\t\t\tDescription: "Stage transition desc.",
\t\t\tLabels: []factoryfile.ScoreLabelSpec{
\t\t\t\t{Value: "consistent", Description: "Consistent.", Score: 1},
\t\t\t},
\t\t\tThreshold:       0.5,
\t\t\tSamplingRate:    "10",
\t\t\tSelfImprovement: true,
\t\t},
\t}
}
'''

WORKER_TEMPLATES = {
    "foreman.md": "# Foreman\n\nCoordinate work.\n",
    "worker.md": "# Task Worker\n\nDo lifecycle work.\n",
    "researcher.md": "# Researcher\n\nAnswer bounded questions.\n",
}

STAGE_PROMPTS = {
    "research": "# Research\n\nLook up the answer.\n",
    "triage": "# Triage\n\nInvestigate scope.\n",
    "spec": "# Spec\n\nWrite a short spec.\n",
    "implement": "# Implement\n\nBuild and verify.\n",
    "review": "# Review\n\nCheck the diff.\n",
}

AUTOMATION_PROMPTS = {
    "automations/github-pr-closed-or-merged.md": "PR closed or merged.\n",
    "blueprint/automations/github-pr-labeled.md": "PR labeled for review.\n",
    "automations/github-pr-review-submitted.md": "PR review submitted.\n",
}


def write_warp_server_fixture(root: Path, foreman_model: str = "gpt-6-1-sol-high", init_git: bool = True) -> str:
    defaults = root / vdb.DEFAULTS_ROOT
    defaults.mkdir(parents=True, exist_ok=True)
    (defaults / "seeds.go").write_text(make_seeds_go(foreman_model))
    (defaults / "blueprint.go").write_text(BLUEPRINT_GO)
    (defaults / "scorers.go").write_text(SCORERS_GO)

    for name, body in WORKER_TEMPLATES.items():
        p = defaults / "blueprint" / "workers" / name
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(body)
    for name, body in STAGE_PROMPTS.items():
        p = defaults / "blueprint" / "stages" / f"{name}.md"
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(body)
    for rel, _ in vdb.EXPECTED_SKILL_FILES:
        p = defaults / "skills" / rel
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(f"# Skill {rel}\n")
    for _, _, _, rubric_rel in vdb.EXPECTED_SCORERS:
        p = defaults / rubric_rel
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(f"Rubric for {rubric_rel}.\n")
    for rel, body in AUTOMATION_PROMPTS.items():
        p = defaults / rel
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(body)

    if not init_git:
        return ""
    subprocess.run(["git", "init", "-q"], cwd=root, check=True)
    subprocess.run(["git", "add", "-A"], cwd=root, check=True)
    subprocess.run(
        ["git", "-c", "user.email=test@example.com", "-c", "user.name=test", "commit", "-q", "-m", "seed"],
        cwd=root,
        check=True,
    )
    return subprocess.run(
        ["git", "rev-parse", "HEAD"], cwd=root, capture_output=True, text=True, check=True
    ).stdout.strip()


def _indent_block(text: str, spaces: int) -> str:
    prefix = " " * spaces
    lines = text[:-1].split("\n") if text.endswith("\n") else text.split("\n")
    return "|\n" + "\n".join((prefix + line) if line else "" for line in lines)


def write_matching_example(root: Path, foreman_model: str = "gpt-6-1-sol-high") -> None:
    model_consts = vdb.parse_seed_model_consts(make_seeds_go(foreman_model))
    workers = vdb.parse_blueprint_workers(BLUEPRINT_GO, model_consts)
    for go_key, slug, expected_role, tpl_file in vdb.WORKERS:
        _, desc, model = workers[go_key]
        body = vdb.render_expected_prompt(WORKER_TEMPLATES[tpl_file], is_foreman=(slug == "foreman"))
        fm = ["---", f"description: {desc}"]
        if expected_role:
            fm.append(f"workerRole: {expected_role}")
        fm.extend([f"model: {model}", "---"])
        p = root / "workers" / slug / "worker.md"
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text("\n".join(fm) + "\n" + body + "\n")

    factory_yaml = f"""schemaVersion: v1alpha1
name: warp-default-blueprint
repositories:
  - owner: acme
    name: api-service
workerDefaults:
  model: {foreman_model}
  runner: linux-standard
blueprint:
  worker: foreman
  start:
    to:
      - stage: research
        when: "Bounded question."
      - stage: work
        when: "Change request. Default."
  stages:
    research:
      description: Find answers.
      worker: researcher
      inputs: |-
        question: Exact question.
      outputs: |-
        outcome: answered or needs_worker.
      prompt: {_indent_block(STAGE_PROMPTS["research"], 8)}
      to:
        - stage: work
          when: "Needs worker."
        - stage: end
          when: "Answered."
    work:
      description: Carry out work.
      worker: task-worker
      inputs: "request: User request."
      outputs: "result: pr_delivered."
      start:
        to:
          - stage: triage
            when: "Default."
      stages:
        triage:
          description: Triage.
          worker: task-worker
          outputs: "goal: change."
          prompt: {_indent_block(STAGE_PROMPTS["triage"], 12)}
          gates:
            scoping:
              when: "Goal unclear."
              prompt: "Ask once."
              outputs: "User answers."
          to:
            - stage: spec
              when: "Needs spec."
            - stage: implement
              when: "Ready."
        spec:
          description: Spec.
          worker: task-worker
          inputs: "contract: Findings."
          outputs: "spec_pr: Draft PR."
          prompt: {_indent_block(STAGE_PROMPTS["spec"], 12)}
          gates:
            scoping:
              when: "Direct entry open ask."
              prompt: "Send asks."
              outputs: "User answers."
            approval:
              when: "Spec committed."
              prompt: "Ask approval."
              outputs: "approved or declined."
          to:
            - stage: implement
              when: "Approved."
        implement:
          description: Implement.
          worker: task-worker
          inputs: "authorization: Approved."
          outputs: "change: PR."
          prompt: {_indent_block(STAGE_PROMPTS["implement"], 12)}
          gates:
            scoping:
              when: "Direct entry open ask."
              prompt: "Send asks."
              outputs: "User answers."
          to:
            - stage: review
              when: "Review."
        review:
          description: Review.
          worker: task-worker
          outputs: "verdict: accepted."
          prompt: {_indent_block(STAGE_PROMPTS["review"], 12)}
          to:
            - stage: end
              when: "Accepted."
      gates:
        handoff:
          when: "PR delivered."
          prompt: "Present PR."
          outputs: "merged or closed."
      to:
        - stage: end
          when: "Merged."
"""
    (root / "factory.yaml").write_text(factory_yaml)

    for rel, is_exec in vdb.EXPECTED_SKILL_FILES:
        p = root / "skills" / rel
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(f"# Skill {rel}\n")
        if is_exec:
            p.chmod(p.stat().st_mode | stat.S_IXUSR | stat.S_IXGRP | stat.S_IXOTH)

    scorer_meta = vdb.parse_scorer_metadata(SCORERS_GO)
    for name, target_key, targets, rubric_rel in vdb.EXPECTED_SCORERS:
        meta = scorer_meta[name]
        lines = ["---", f"name: {name}", f"description: {meta['description']}", f"{target_key}:"]
        for t in targets:
            lines.append(f"  - {t}")
        lines.append("labels:")
        for lbl in meta["labels"]:
            lines.append(f"  - value: {lbl['value']}")
            lines.append(f"    description: \"{lbl['description']}\"")
            lines.append(f"    score: {lbl['score']}")
        lines.extend([
            f"passingScore: {meta['passingScore']}",
            f"samplingRate: {meta['samplingRate']}",
            f"model: {vdb.EXPECTED_SCORER_MODEL}",
            "selfImprovement: true",
            "---",
        ])
        p = root / "scorers" / name / "scorer.md"
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text("\n".join(lines) + f"\nRubric for {rubric_rel}.\n")

    for name, expected_stage, prompt_rel in vdb.EXPECTED_AUTOMATIONS:
        lines = ["---"]
        if expected_stage:
            lines.append(f"stage: {expected_stage}")
        lines.extend(["triggers:", "  - provider: github", "    event: issue_labeled", "---"])
        body = AUTOMATION_PROMPTS[prompt_rel] if prompt_rel else ""
        p = root / "automations" / name / "automation.md"
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text("\n".join(lines) + "\n" + body)


def run_script(*args: str) -> subprocess.CompletedProcess:
    return subprocess.run(
        [sys.executable, str(SCRIPT), *args], capture_output=True, text=True
    )


class VerifyDefaultBlueprintTest(unittest.TestCase):
    def test_matching_checkout_and_tree_passes(self):
        with tempfile.TemporaryDirectory() as ws, tempfile.TemporaryDirectory() as ex:
            ws_root, ex_root = Path(ws), Path(ex) / "bp"
            sha = write_warp_server_fixture(ws_root)
            write_matching_example(ex_root)
            result = run_script("--warp-server", str(ws_root), "--example", str(ex_root), "--ref", sha)
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
            self.assertIn("OK", result.stdout)
            self.assertIn(sha, result.stdout)

    def test_diverged_worker_model_fails(self):
        with tempfile.TemporaryDirectory() as ws, tempfile.TemporaryDirectory() as ex:
            ws_root, ex_root = Path(ws), Path(ex) / "bp"
            sha = write_warp_server_fixture(ws_root)
            write_matching_example(ex_root)
            worker = ex_root / "workers" / "foreman" / "worker.md"
            worker.write_text(worker.read_text().replace("gpt-6-1-sol-high", "gpt-5-5-high"))
            result = run_script("--warp-server", str(ws_root), "--example", str(ex_root), "--ref", sha)
            self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
            self.assertIn("DIVERGED", result.stdout)
            self.assertIn("workers/foreman", result.stdout)

    def test_diverged_inline_stage_prompt_fails(self):
        with tempfile.TemporaryDirectory() as ws, tempfile.TemporaryDirectory() as ex:
            ws_root, ex_root = Path(ws), Path(ex) / "bp"
            sha = write_warp_server_fixture(ws_root)
            write_matching_example(ex_root)
            fy = ex_root / "factory.yaml"
            fy.write_text(fy.read_text().replace("Build and verify.", "Build without verifying."))
            result = run_script("--warp-server", str(ws_root), "--example", str(ex_root), "--ref", sha)
            self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
            self.assertIn("blueprint.stages.work.stages.implement.prompt", result.stdout)

    def test_missing_spec_approval_gate_fails(self):
        with tempfile.TemporaryDirectory() as ws, tempfile.TemporaryDirectory() as ex:
            ws_root, ex_root = Path(ws), Path(ex) / "bp"
            sha = write_warp_server_fixture(ws_root)
            write_matching_example(ex_root)
            fy = ex_root / "factory.yaml"
            approval_block = (
                "            approval:\n"
                '              when: "Spec committed."\n'
                '              prompt: "Ask approval."\n'
                '              outputs: "approved or declined."\n'
            )
            content = fy.read_text()
            self.assertIn(approval_block, content)
            fy.write_text(content.replace(approval_block, "", 1))
            result = run_script("--warp-server", str(ws_root), "--example", str(ex_root), "--ref", sha)
            self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
            self.assertIn("DIVERGED", result.stdout)
            self.assertIn("blueprint.stages.work.stages.spec.gates.approval", result.stdout)

    def test_diverged_skill_and_missing_exec_bit_fail(self):
        with tempfile.TemporaryDirectory() as ws, tempfile.TemporaryDirectory() as ex:
            ws_root, ex_root = Path(ws), Path(ex) / "bp"
            sha = write_warp_server_fixture(ws_root)
            write_matching_example(ex_root)
            script = ex_root / "skills" / "github" / "scripts" / "resolve-threads"
            script.chmod(0o644)
            (ex_root / "skills" / "slack" / "SKILL.md").write_text("Modified.\n")
            result = run_script("--warp-server", str(ws_root), "--example", str(ex_root), "--ref", sha)
            self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
            self.assertIn("missing executable bit", result.stdout)
            self.assertIn("skills/slack/SKILL.md", result.stdout)

    def test_diverged_scorer_fails(self):
        with tempfile.TemporaryDirectory() as ws, tempfile.TemporaryDirectory() as ex:
            ws_root, ex_root = Path(ws), Path(ex) / "bp"
            sha = write_warp_server_fixture(ws_root)
            write_matching_example(ex_root)
            scorer = ex_root / "scorers" / "Code Quality" / "scorer.md"
            scorer.write_text(scorer.read_text().replace("samplingRate: 10", "samplingRate: 25"))
            result = run_script("--warp-server", str(ws_root), "--example", str(ex_root), "--ref", sha)
            self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
            self.assertIn("scorers/Code Quality", result.stdout)

    def test_wrong_commit_checkout_returns_exit_2(self):
        with tempfile.TemporaryDirectory() as ws, tempfile.TemporaryDirectory() as ex:
            ws_root, ex_root = Path(ws), Path(ex) / "bp"
            actual_head = write_warp_server_fixture(ws_root, foreman_model="claude-9000-opus")
            write_matching_example(ex_root, foreman_model="claude-9000-opus")
            pinned_ref = "0" * 40
            result = run_script("--warp-server", str(ws_root), "--example", str(ex_root), "--ref", pinned_ref)
            self.assertEqual(result.returncode, 2, result.stdout + result.stderr)
            self.assertIn("NOT VERIFIED", result.stderr)
            self.assertIn(actual_head, result.stderr)
            self.assertNotIn("OK", result.stdout)

    def test_non_git_directory_returns_exit_2(self):
        with tempfile.TemporaryDirectory() as ws, tempfile.TemporaryDirectory() as ex:
            ws_root, ex_root = Path(ws), Path(ex) / "bp"
            write_warp_server_fixture(ws_root, init_git=False)
            write_matching_example(ex_root)
            result = run_script("--warp-server", str(ws_root), "--example", str(ex_root))
            self.assertEqual(result.returncode, 2, result.stdout + result.stderr)
            self.assertIn("NOT VERIFIED", result.stderr)


if __name__ == "__main__":
    unittest.main()
