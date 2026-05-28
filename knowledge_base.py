"""
knowledge_base.py
-----------------
Predefined rules and facts for the Medical Diagnosis Expert System.
Rules are loaded into the ForwardChainingEngine at startup.
"""

from rule_engine import Rule, RuleCategory, ForwardChainingEngine


# ─────────────────────────────────────────────────────────────
# Base Fact Vocabulary  (grouped for documentation purposes)
# ─────────────────────────────────────────────────────────────

FACT_GROUPS = {
    "Symptoms": [
        "fever", "headache", "cough", "sore throat", "runny nose",
        "fatigue", "body aches", "nausea", "vomiting", "diarrhea",
        "loss of smell", "loss of taste", "shortness of breath",
        "chest tightness", "rash", "jaundice",
    ],
    "Clinical Signs": [
        "high temperature (>38.5c)", "low blood pressure",
        "rapid heart rate", "swollen lymph nodes",
        "stiff neck", "pale complexion",
    ],
    "Patient History": [
        "diabetes", "hypertension", "asthma",
        "immunocompromised", "recent travel",
        "elderly patient", "smoker", "recent surgery",
    ],
    "Vitals": [
        "spo2 < 94%", "spo2 < 90%",
        "heart rate > 120", "temperature > 39c",
        "temperature > 40c", "respiratory rate > 25",
    ],
}

ALL_BASE_FACTS = [f for group in FACT_GROUPS.values() for f in group]


# ─────────────────────────────────────────────────────────────
# Rule Definitions
# ─────────────────────────────────────────────────────────────

RULES = [
    # ── Tier 1: Primary diagnosis ───────────────────────────
    Rule(
        id="R01", name="Common Cold",
        conditions=["runny nose", "sore throat", "cough"],
        conclusion="common cold likely",
        category=RuleCategory.DIAGNOSTIC,
        description="Classic presentation of rhinovirus / adenovirus upper-respiratory infection.",
    ),
    Rule(
        id="R02", name="Influenza",
        conditions=["fever", "body aches", "fatigue", "cough"],
        conclusion="influenza likely",
        category=RuleCategory.DIAGNOSTIC,
        description="Sudden-onset high fever with myalgia and cough is the hallmark of influenza.",
    ),
    Rule(
        id="R03", name="COVID-19 (mild)",
        conditions=["fever", "cough", "loss of smell", "loss of taste"],
        conclusion="covid-19 (mild) suspected",
        category=RuleCategory.DIAGNOSTIC,
        description="Anosmia/ageusia combined with fever and cough is highly specific for COVID-19.",
    ),
    Rule(
        id="R04", name="Viral Syndrome",
        conditions=["fever", "fatigue", "body aches"],
        conclusion="viral syndrome",
        category=RuleCategory.DIAGNOSTIC,
        description="Non-specific viral illness — further differentiation required.",
    ),
    Rule(
        id="R05", name="Gastroenteritis",
        conditions=["nausea", "vomiting", "diarrhea"],
        conclusion="gastroenteritis likely",
        category=RuleCategory.DIAGNOSTIC,
        description="GI triad; may be viral (norovirus) or bacterial.",
    ),
    Rule(
        id="R06", name="Dengue Fever",
        conditions=["fever", "rash", "body aches", "low blood pressure"],
        conclusion="dengue fever suspected",
        category=RuleCategory.DIAGNOSTIC,
        description="Dengue triad: high fever, maculopapular rash, thrombocytopenia marker.",
    ),
    Rule(
        id="R07", name="Asthma Exacerbation",
        conditions=["asthma", "shortness of breath", "chest tightness"],
        conclusion="asthma exacerbation likely",
        category=RuleCategory.DIAGNOSTIC,
        description="Known asthmatic with bronchospasm symptoms.",
    ),

    # ── Tier 2: Risk profiling (chained) ────────────────────
    Rule(
        id="R08", name="High-Risk Patient",
        conditions=["elderly patient", "diabetes"],
        conclusion="high-risk patient profile",
        category=RuleCategory.INFO,
        description="Comorbidities elevate risk of complications.",
    ),

    # ── Tier 2: Clinical escalation (chained) ───────────────
    Rule(
        id="R09", name="Respiratory Distress",
        conditions=["shortness of breath", "spo2 < 94%"],
        conclusion="respiratory distress",
        category=RuleCategory.WARNING,
        description="SpO2 below threshold with dyspnoea indicates overt respiratory compromise.",
    ),
    Rule(
        id="R10", name="Possible Meningitis",
        conditions=["high temperature (>38.5c)", "stiff neck", "headache"],
        conclusion="possible meningitis — urgent evaluation",
        category=RuleCategory.WARNING,
        description="Kernig/Brudzinski signs plus fever: classic meningism presentation.",
    ),

    # ── Tier 3: Multi-step chained conclusions ───────────────
    Rule(
        id="R11", name="Severe Hypoxia",
        conditions=["spo2 < 90%", "respiratory distress"],      # chains from R09
        conclusion="severe hypoxia — immediate care needed",
        category=RuleCategory.WARNING,
        description="Chained from R09: profound hypoxia demands emergency intervention.",
    ),
    Rule(
        id="R12", name="Viral Gastroenteritis",
        conditions=["gastroenteritis likely", "fever"],          # chains from R05
        conclusion="viral gastroenteritis",
        category=RuleCategory.DIAGNOSTIC,
        description="Chained from R05: fever differentiates viral vs non-infectious GI.",
    ),
    Rule(
        id="R13", name="High-Risk Influenza",
        conditions=["influenza likely", "high-risk patient profile"],  # chains R02 + R08
        conclusion="high-risk influenza — escalate care",
        category=RuleCategory.WARNING,
        description="Chained from R02 + R08: vulnerable patient with confirmed flu needs monitoring.",
    ),
    Rule(
        id="R14", name="Travel-Related Illness",
        conditions=["viral syndrome", "recent travel"],          # chains from R04
        conclusion="travel-related illness — evaluate for malaria/dengue",
        category=RuleCategory.INFO,
        description="Chained from R04: febrile traveller needs tropical disease screen.",
    ),
    Rule(
        id="R15", name="Antibiotic Indicated",
        conditions=["possible meningitis — urgent evaluation",
                    "high-risk patient profile"],                 # chains R10 + R08
        conclusion="antibiotic treatment indicated",
        category=RuleCategory.TREATMENT,
        description="Chained from R10 + R08: empirical antibiotics before LP results.",
    ),
]


# ─────────────────────────────────────────────────────────────
# Factory
# ─────────────────────────────────────────────────────────────

def build_engine() -> ForwardChainingEngine:
    """Instantiate and populate the inference engine with all rules."""
    engine = ForwardChainingEngine()
    for rule in RULES:
        engine.add_rule(rule)
    return engine
