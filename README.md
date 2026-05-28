# Project 2 — Rule-Based Expert System

## Overview

A fully working **forward-chaining inference engine** built in Python. The system accepts user facts (symptoms), applies IF-THEN production rules from a knowledge base, and derives conclusions through multi-step rule chaining. Every reasoning step is logged so the user can trace the full inference path.

---

## Project Structure

```
expert_system/
├── rule_engine.py       Core inference engine (ForwardChainingEngine)
├── knowledge_base.py    Rules + facts (medical diagnosis domain)
├── main.py              Interactive CLI application
├── tests.py             Unit test suite (22 tests)
└── README.md            This file
```

---

## Requirements

- Python 3.8 or later
- No external dependencies (stdlib only)

---

## Running the Project

### Interactive mode
```bash
python main.py
```

### Run all demo scenarios
```bash
python main.py --demo
```

### Pass facts directly
```bash
python main.py --facts "fever,cough,loss of smell,loss of taste"
```

### Print the knowledge base
```bash
python main.py --rules
```

### Run unit tests
```bash
python tests.py
```

---

## Key Design Decisions

### Forward Chaining (Data-Driven)
The engine starts from known facts and fires rules whose conditions are satisfied, adding conclusions to the working memory. It repeats until no new facts can be derived (fixed-point / saturation). This is the standard "Rete" algorithm simplified.

### Multi-Step Rule Chaining
Rules deliberately depend on conclusions of other rules. For example:
- `R02` derives `influenza likely` from symptoms
- `R08` derives `high-risk patient profile` from comorbidities
- `R13` chains both outputs → `high-risk influenza — escalate care`

The engine handles this automatically across multiple passes.

### Inference Logging
Every step is recorded as an `InferenceStep` object, capturing:
- Which rule fired
- Which conditions were satisfied
- Whether a new fact was derived
- The pass number (for tracing multi-step chains)

### Modular Architecture
- `rule_engine.py` is domain-agnostic — it knows nothing about medicine.
- `knowledge_base.py` holds all domain knowledge.
- New domains can be created by replacing the knowledge base alone.

---

## Rule Categories

| Category   | Meaning                                      |
|------------|----------------------------------------------|
| diagnostic | A probable diagnosis conclusion              |
| warning    | Urgent / escalation required                 |
| treatment  | A treatment action is indicated              |
| info       | Supporting inference fact (intermediate)     |

---

## Demo Scenarios

| Scenario | Input Facts | Chain |
|---|---|---|
| A – High-risk influenza | fever + body aches + fatigue + cough + elderly + diabetes | R02 + R08 → R13 |
| B – Severe hypoxia | shortness of breath + SpO2 < 94% + SpO2 < 90% | R09 → R11 |
| C – Antibiotic indicated | high temp + stiff neck + headache + elderly + diabetes | R10 + R08 → R15 |
| D – COVID-19 mild | fever + cough + loss of smell + loss of taste | R03 direct |
| E – Travel-related illness | fever + fatigue + body aches + recent travel | R04 → R14 |

---

## Requirements Checklist

| Requirement | Status |
|---|---|
| Small rule engine (IF-THEN rules) | ✅ `rule_engine.py` — `Rule` dataclass + `ForwardChainingEngine` |
| Facts base | ✅ `knowledge_base.py` — 15 rules, 4 fact groups, 40+ base facts |
| Accept user facts (symptoms) | ✅ Interactive CLI + `--facts` flag + number menu |
| Forward chaining inference | ✅ Multi-pass fixed-point saturation algorithm |
| Multi-step rule chaining | ✅ 3-level chains demonstrated in all demo scenarios |
| Inference step log | ✅ Full `InferenceStep` log with event type, rule, conditions, new fact |
| Unit tests | ✅ 22 tests across 3 test classes |
