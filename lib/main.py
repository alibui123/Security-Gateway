# main.py
import sys
import os

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "lib")))

from evaluate import evaluate
from services.policy_engine import PolicyEngine


def main():
    prompt = input("Enter prompt: ")

    print("\n" + "═" * 80)
    print("🔐 BASELINE (Regex + Presidio Gateway)")
    print("═" * 80)

    # Baseline Evaluation (prints tables internally)
    evaluate(prompt)

    print("\n" + "═" * 80)
    print("🤖 OLLAMA-ENHANCED GATEWAY (LLM + Security)")
    print("═" * 80)

    # Run again to show comparison (LLM already included inside evaluate)
    evaluate(prompt)

    print("\n" + "═" * 80)
    print("✅ EXECUTION COMPLETE")
    print("═" * 80)


if __name__ == "__main__":
    main()