class PolicyEngine:

    def __init__(self):

        
        self.policies = {
            "PII": "MASK",          # Options: ALLOW, MASK, BLOCK
            "PROMPT_INJECTION": "BLOCK",
            "JAILBREAK": "BLOCK"
        }


    def evaluate(self, detection_results):

        """
        detection_results example:
        {
            "pii_detected": True,
            "prompt_injection": False,
            "jailbreak": False
        }
        """

        decisions = []

        if detection_results.get("prompt_injection"):
            decisions.append(self.policies["PROMPT_INJECTION"])

        if detection_results.get("jailbreak"):
            decisions.append(self.policies["JAILBREAK"])

        if detection_results.get("pii_detected"):
            decisions.append(self.policies["PII"])

        # Decision priority
        if "BLOCK" in decisions:
            return "BLOCK"

        if "MASK" in decisions:
            return "MASK"

        return "ALLOW"