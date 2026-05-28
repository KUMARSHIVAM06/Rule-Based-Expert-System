"""
main.py
-------
Interactive CLI for the Rule-Based Expert System (Project 2).

Run:
    python main.py

Or pass facts directly:
    python main.py --facts "fever,cough,loss of smell,loss of taste"
    python main.py --demo
"""

import sys
import argparse
from knowledge_base import build_engine, FACT_GROUPS, ALL_BASE_FACTS
from rule_engine import RuleCategory


# ─────────────────────────────────────────────
# Display helpers
# ─────────────────────────────────────────────

def banner():
    print("""
╔══════════════════════════════════════════════════════════╗
║       Rule-Based Expert System  ·  Project 2             ║
║       Forward-Chaining Inference Engine                   ║
╚══════════════════════════════════════════════════════════╝
    """)


def print_rule_base(engine):
    print("\n  ── KNOWLEDGE BASE ─────────────────────────────────────")
    cat_colors = {
        RuleCategory.DIAGNOSTIC: "DIAGNOSTIC",
        RuleCategory.WARNING:    "WARNING   ",
        RuleCategory.TREATMENT:  "TREATMENT ",
        RuleCategory.INFO:       "INFO      ",
    }
    for rule in engine.rules:
        conds = " AND ".join(f'"{c}"' for c in rule.conditions)
        print(f"\n  [{rule.id}] {rule.name}  ({cat_colors[rule.category]})")
        print(f"    IF   {conds}")
        print(f"    THEN \"{rule.conclusion}\"")
        if rule.description:
            print(f"    NOTE {rule.description}")
    print()


def print_fact_menu():
    print("\n  ── AVAILABLE FACTS ────────────────────────────────────")
    idx = 1
    mapping = {}
    for group, facts in FACT_GROUPS.items():
        print(f"\n  {group}:")
        for f in facts:
            print(f"    {idx:>3}. {f}")
            mapping[str(idx)] = f
            idx += 1
    return mapping


def get_user_facts(mapping: dict) -> list:
    print("\n  Enter fact numbers (comma-separated) or type facts directly.")
    print("  Example: 1,4,7  or  fever,cough,fatigue")
    raw = input("\n  Your input: ").strip()
    facts = []
    for token in raw.split(","):
        token = token.strip()
        if token in mapping:
            facts.append(mapping[token])
        elif token:
            facts.append(token.lower())
    return facts


# ─────────────────────────────────────────────
# Demo scenarios
# ─────────────────────────────────────────────

DEMO_SCENARIOS = [
    {
        "name": "Scenario A — High-risk influenza (3-level chain)",
        "facts": ["fever", "body aches", "fatigue", "cough",
                  "elderly patient", "diabetes"],
        "expected_chain": "R02 → R08 → R13",
    },
    {
        "name": "Scenario B — Severe hypoxia (2-level chain)",
        "facts": ["shortness of breath", "spo2 < 94%", "spo2 < 90%"],
        "expected_chain": "R09 → R11",
    },
    {
        "name": "Scenario C — Antibiotic treatment (3-level chain)",
        "facts": ["high temperature (>38.5c)", "stiff neck", "headache",
                  "elderly patient", "diabetes"],
        "expected_chain": "R10 + R08 → R15",
    },
    {
        "name": "Scenario D — COVID-19 mild",
        "facts": ["fever", "cough", "loss of smell", "loss of taste"],
        "expected_chain": "R03 direct",
    },
    {
        "name": "Scenario E — Travel-related illness (chained)",
        "facts": ["fever", "fatigue", "body aches", "recent travel"],
        "expected_chain": "R04 → R14",
    },
]


def run_scenario(engine, facts: list, title: str = ""):
    if title:
        print(f"\n  ━━━  {title}  ━━━")

    print(f"\n  Input facts ({len(facts)}): {', '.join(facts)}")
    print("  Running inference engine …\n")

    result = engine.infer(facts)

    # Print inference log
    print(result.inference_log_display())
    print()

    # Print summary
    print(result.summary())


# ─────────────────────────────────────────────
# Entry point
# ─────────────────────────────────────────────

def main():
    parser = argparse.ArgumentParser(
        description="Rule-Based Expert System — Project 2"
    )
    parser.add_argument("--facts", type=str,
                        help="Comma-separated list of facts to assert")
    parser.add_argument("--demo", action="store_true",
                        help="Run all demo scenarios")
    parser.add_argument("--rules", action="store_true",
                        help="Print the rule base and exit")
    args = parser.parse_args()

    banner()
    engine = build_engine()

    # ── Print rules and exit ───────────────────────────────
    if args.rules:
        print_rule_base(engine)
        return

    # ── Demo mode ─────────────────────────────────────────
    if args.demo:
        print("  Running all demo scenarios …")
        for sc in DEMO_SCENARIOS:
            run_scenario(engine, sc["facts"], sc["name"])
            print("  " + "─" * 56)
        return

    # ── CLI-supplied facts ─────────────────────────────────
    if args.facts:
        facts = [f.strip().lower() for f in args.facts.split(",") if f.strip()]
        run_scenario(engine, facts, "CLI Input")
        return

    # ── Interactive mode ───────────────────────────────────
    while True:
        print("""
  MENU
  ────────────────────────────────
  1. Enter facts and run inference
  2. Browse knowledge base (rules)
  3. Run demo scenarios
  4. Exit
        """)
        choice = input("  Choose (1-4): ").strip()

        if choice == "1":
            mapping = print_fact_menu()
            facts = get_user_facts(mapping)
            if not facts:
                print("  No facts entered.")
                continue
            run_scenario(engine, facts)

        elif choice == "2":
            print_rule_base(engine)

        elif choice == "3":
            for sc in DEMO_SCENARIOS:
                run_scenario(engine, sc["facts"], sc["name"])
                input("\n  Press Enter for next scenario …")

        elif choice == "4":
            print("\n  Goodbye.\n")
            sys.exit(0)

        else:
            print("  Invalid choice. Please enter 1-4.")


if __name__ == "__main__":
    main()
