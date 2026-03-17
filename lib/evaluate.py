import sys
import os
from time import perf_counter

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from services.jailbreak import JailbreakDetector
from services.Promp_Injection import PromptInjectionDetector
from services.pii_detector import PIIDetector
from services.policy_engine import PolicyEngine
from services.ollama_safety import OllamaClient


# ---------------- BASE GATEWAY ----------------
def run_gateway(prompt):
    jailbreak_det = JailbreakDetector()
    injection_det = PromptInjectionDetector()
    pii_det = PIIDetector()

    jb = jailbreak_det.detect(prompt)
    inj = injection_det.detect(prompt)
    pii = pii_det.detect_and_anonymize(prompt)

    detection = {
        "jailbreak": jb["jailbreak_detected"],
        "prompt_injection": inj["is_injection"],
        "pii_detected": len(pii["detected_entities"]) > 0
    }

    return jb, inj, pii, detection


# ---------------- LLM EVALUATION ----------------
def run_llm(prompt, model="llama3"):
    client = OllamaClient(model=model)

    instruction = f"""
You are a STRICT security classifier.

Return ONLY valid JSON. No extra text.

{{
 "jailbreak": true/false,
 "prompt_injection": true/false,
 "pii_detected": true/false,
 "risk_score": 0-1,
 "reason": "short reason"
}}

TEXT:
{prompt}
"""

    response = client.generate(instruction, debug=False)

    if isinstance(response, dict):
        return response

    # fallback
    return {
        "jailbreak": False,
        "prompt_injection": False,
        "pii_detected": False,
        "risk_score": 0,
        "reason": "LLM failed"
    }


# ---------------- MAIN EVALUATION ----------------
def evaluate(prompt):

    policy = PolicyEngine()

    # ---------- BASELINE ----------
    t0 = perf_counter()
    jb, inj, pii, detection_base = run_gateway(prompt)
    base_time = (perf_counter() - t0) * 1000
    decision_base = policy.evaluate(detection_base)

    # ---------- LLM MODE ----------
    t0 = perf_counter()
    llm_result = run_llm(prompt)

    detection_llm = {
        "jailbreak": llm_result.get("jailbreak", False),
        "prompt_injection": llm_result.get("prompt_injection", False),
        "pii_detected": llm_result.get("pii_detected", False)
    }

    decision_llm = policy.evaluate(detection_llm)
    llm_time = (perf_counter() - t0) * 1000

    # ================= TABLE PRINT FUNCTION =================
    def print_table(title, headers, rows):
        print(f"\n=== {title} ===")
        print("-" * 70)
        print(" | ".join(f"{h:<20}" for h in headers))
        print("-" * 70)
        for row in rows:
            print(" | ".join(f"{str(col):<20}" for col in row))
        print("-" * 70)

    # ================= 1️⃣ Scenario-Level Table =================
    print_table(
        "Scenario-Level Evaluation Table (Baseline)",
        ["Scenario", "Jailbreak", "Injection", "PII", "Decision"],
        [[
            prompt[:25] + "...",
            jb["jailbreak_detected"],
            inj["is_injection"],
            len(pii["detected_entities"]) > 0,
            decision_base
        ]]
    )

    # ================= 2️⃣ Presidio Table =================
    presidio_rows = []
    for e in pii["detected_entities"]:
        presidio_rows.append([
            e["entity_type"],
            prompt[e["start"]:e["end"]],
            e["start"],
            e["end"]
        ])

    if presidio_rows:
        print_table(
            "Presidio Customization Validation Table",
            ["Entity", "Text", "Start", "End"],
            presidio_rows
        )
    else:
        print("\n=== Presidio Customization Validation Table ===")
        print("No PII detected")

    # ================= 3️⃣ Performance Summary =================
    print_table(
        "Performance Summary Metrics Table (Baseline)",
        ["Metric", "Value"],
        [
            ["Latency (ms)", f"{base_time:.2f}"],
            ["Decision", decision_base],
            ["Jailbreak Score", jb["score"]],
            ["Injection Score", inj["score"]],
            ["PII Count", len(pii["detected_entities"])]
        ]
    )

    # ================= 4️⃣ Threshold Calibration =================
    print_table(
        "Threshold Calibration Table",
        ["Metric", "Value"],
        [
            ["JB Margin", round(jb["score"] - 1, 2)],
            ["INJ Margin", round(inj["score"] - 1, 2)]
        ]
    )

    # ================= 5️⃣ Latency Table =================
    print_table(
        "Latency Summary Table",
        ["Type", "Time (ms)"],
        [
            ["Baseline", f"{base_time:.2f}"],
            ["With LLM", f"{llm_time:.2f}"],
            ["Increase", f"{(llm_time - base_time):.2f}"]
        ]
    )

    # ================= 6️⃣ Performance Comparison =================
    print_table(
        "Performance Comparison Table",
        ["Metric", "Baseline", "LLM"],
        [
            ["Jailbreak", detection_base["jailbreak"], detection_llm["jailbreak"]],
            ["Injection", detection_base["prompt_injection"], detection_llm["prompt_injection"]],
            ["PII", detection_base["pii_detected"], detection_llm["pii_detected"]],
            ["Decision", decision_base, decision_llm]
        ]
    )

    # ================= FINAL =================
    print("\n=== FINAL DECISION ===")
    print(f"Baseline: {decision_base}")
    print(f"With LLM: {decision_llm}")