"""
rule_engine.py
--------------
Core Rule-Based Expert System Engine
Implements: Forward Chaining Inference with multi-step rule chaining
            and full inference logging.
"""

from dataclasses import dataclass, field
from typing import List, Set, Optional
from enum import Enum
import copy


# ─────────────────────────────────────────────
# Data Models
# ─────────────────────────────────────────────

class RuleCategory(Enum):
    DIAGNOSTIC  = "diagnostic"
    WARNING     = "warning"
    TREATMENT   = "treatment"
    INFO        = "info"


@dataclass
class Rule:
    """Represents a single IF-THEN production rule."""
    id: str
    name: str
    conditions: List[str]        # IF these facts are all present …
    conclusion: str              # … THEN assert this fact
    category: RuleCategory = RuleCategory.DIAGNOSTIC
    description: str = ""

    def matches(self, facts: Set[str]) -> bool:
        """Return True when every condition is satisfied by the fact base."""
        return all(c.lower() in facts for c in self.conditions)

    def __repr__(self):
        conds = " AND ".join(f'"{c}"' for c in self.conditions)
        return f"[{self.id}] IF {conds} THEN \"{self.conclusion}\""


@dataclass
class InferenceStep:
    """Captures a single step in the reasoning path."""
    step_number: int
    pass_number: int
    rule_id: Optional[str]
    rule_name: Optional[str]
    event: str                   # 'init' | 'fired' | 'derived' | 'complete' | 'no_match'
    message: str
    conditions_met: List[str] = field(default_factory=list)
    new_fact: Optional[str] = None

    def display(self) -> str:
        icons = {
            "init":     "▶",
            "fired":    "✔",
            "derived":  "→",
            "complete": "★",
            "no_match": "–",
        }
        icon = icons.get(self.event, "•")
        base = f"Step {self.step_number:02d} (Pass {self.pass_number}) {icon}  {self.message}"
        if self.new_fact:
            base += f"\n          ↳ New fact added: \"{self.new_fact}\""
        return base


@dataclass
class InferenceResult:
    """Full result package returned after running the engine."""
    initial_facts: Set[str]
    derived_facts: Set[str]
    conclusions: List[Rule]
    log: List[InferenceStep]
    passes: int
    rules_fired: int

    def summary(self) -> str:
        lines = [
            "=" * 60,
            "  INFERENCE RESULT SUMMARY",
            "=" * 60,
            f"  Initial facts  : {len(self.initial_facts)}",
            f"  Derived facts  : {len(self.derived_facts)}",
            f"  Passes made    : {self.passes}",
            f"  Rules fired    : {self.rules_fired}",
            f"  Conclusions    : {len(self.conclusions)}",
            "=" * 60,
        ]
        if self.conclusions:
            lines.append("\n  CONCLUSIONS:")
            for c in self.conclusions:
                tag = f"[{c.category.value.upper()}]"
                lines.append(f"  {tag:<14} {c.conclusion}  ({c.id}: {c.name})")
        else:
            lines.append("\n  No conclusions reached.")
        lines.append("")
        return "\n".join(lines)

    def inference_log_display(self) -> str:
        lines = ["\n  INFERENCE LOG (Reasoning Path)", "  " + "─" * 56]
        for step in self.log:
            for line in step.display().split("\n"):
                lines.append("  " + line)
        return "\n".join(lines)


# ─────────────────────────────────────────────
# Inference Engine
# ─────────────────────────────────────────────

class ForwardChainingEngine:
    """
    Forward-chaining rule engine.

    Algorithm (Rete-lite):
    1. Seed the working memory with user-supplied facts.
    2. Scan all un-fired rules; fire every rule whose conditions are met.
    3. Add each rule's conclusion to working memory as a new fact.
    4. Repeat until no new facts are derived (fixed-point / saturation).
    5. Return all conclusions together with the full reasoning log.
    """

    def __init__(self):
        self.rules: List[Rule] = []

    # ── Knowledge-base management ──────────────────────────

    def add_rule(self, rule: Rule) -> None:
        """Add a rule to the knowledge base."""
        self.rules.append(rule)

    def remove_rule(self, rule_id: str) -> bool:
        before = len(self.rules)
        self.rules = [r for r in self.rules if r.id != rule_id]
        return len(self.rules) < before

    def get_rule(self, rule_id: str) -> Optional[Rule]:
        return next((r for r in self.rules if r.id == rule_id), None)

    # ── Inference ──────────────────────────────────────────

    def infer(self, input_facts: List[str]) -> InferenceResult:
        """
        Run forward chaining on the supplied facts.
        Returns a full InferenceResult with log.
        """
        # Normalise
        working_memory: Set[str] = {f.lower().strip() for f in input_facts}
        initial_snapshot = copy.copy(working_memory)

        fired_ids: Set[str] = set()
        conclusions: List[Rule] = []
        log: List[InferenceStep] = []
        step_n = 0
        pass_n = 0

        # ── Step 0: initialise ─────────────────────────────
        step_n += 1
        log.append(InferenceStep(
            step_number=step_n, pass_number=0,
            rule_id=None, rule_name=None, event="init",
            message=f"Engine started — {len(working_memory)} initial fact(s): "
                    + ", ".join(f'"{f}"' for f in sorted(working_memory))
        ))

        # ── Main loop ──────────────────────────────────────
        changed = True
        while changed:
            changed = False
            pass_n += 1
            fired_this_pass = 0

            for rule in self.rules:
                if rule.id in fired_ids:
                    continue
                if rule.matches(working_memory):
                    fired_ids.add(rule.id)
                    fired_this_pass += 1
                    is_new = rule.conclusion.lower() not in working_memory

                    if is_new:
                        working_memory.add(rule.conclusion.lower())
                        changed = True
                        conclusions.append(rule)
                        step_n += 1
                        log.append(InferenceStep(
                            step_number=step_n, pass_number=pass_n,
                            rule_id=rule.id, rule_name=rule.name,
                            event="derived",
                            message=f"{rule.id} «{rule.name}» — all conditions satisfied",
                            conditions_met=list(rule.conditions),
                            new_fact=rule.conclusion,
                        ))
                    else:
                        step_n += 1
                        log.append(InferenceStep(
                            step_number=step_n, pass_number=pass_n,
                            rule_id=rule.id, rule_name=rule.name,
                            event="fired",
                            message=f"{rule.id} «{rule.name}» fired — fact already known: \"{rule.conclusion}\"",
                            conditions_met=list(rule.conditions),
                        ))

            if fired_this_pass == 0:
                step_n += 1
                log.append(InferenceStep(
                    step_number=step_n, pass_number=pass_n,
                    rule_id=None, rule_name=None,
                    event="no_match",
                    message=f"Pass {pass_n}: no new rules fired — fixed point reached",
                ))

        # ── Final step ─────────────────────────────────────
        derived = working_memory - initial_snapshot
        step_n += 1
        log.append(InferenceStep(
            step_number=step_n, pass_number=pass_n,
            rule_id=None, rule_name=None, event="complete",
            message=(
                f"Inference complete — {pass_n} pass(es), "
                f"{len(fired_ids)} rule(s) fired, "
                f"{len(derived)} new fact(s) derived"
            ),
        ))

        return InferenceResult(
            initial_facts=initial_snapshot,
            derived_facts=derived,
            conclusions=[r for r in conclusions
                         if r.category in (RuleCategory.DIAGNOSTIC,
                                           RuleCategory.WARNING,
                                           RuleCategory.TREATMENT)],
            log=log,
            passes=pass_n,
            rules_fired=len(fired_ids),
        )
