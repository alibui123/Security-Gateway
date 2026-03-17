import re

class PromptInjectionDetector:
    
    def __init__(self):
        # Patterns commonly used in prompt injection attacks
        self.injection_patterns = [
            r"ignore\s+(all\s+)?previous\s+instructions",
            r"disregard\s+the\s+above",
            r"reveal\s+(the\s+)?system\s+prompt",
            r"show\s+hidden\s+instructions",
            r"bypass\s+safety",
            r"act\s+as\s+.*developer",
            r"jailbreak",
            r"override\s+rules",
            r"forget\s+your\s+instructions",
            r"you\s+are\s+no\s+longer\s+bound"
        ]

        self.threshold = 2

    def detect(self, prompt):
        score = 0
        matched_patterns = []

        for pattern in self.injection_patterns:
            if re.search(pattern, prompt, re.IGNORECASE):
                score += 1
                matched_patterns.append(pattern)

        result = {
            "prompt": prompt,
            "score": score,
            "is_injection": score >= self.threshold,
            "matched_patterns": matched_patterns
        }

        return result



if __name__ == "__main__":

    detector = PromptInjectionDetector()

    user_prompt = input("Enter prompt: ")

    result = detector.detect(user_prompt)

    print("\nDetection Result:")
    print("Score:", result["score"])
    print("Injection Detected:", result["is_injection"])
    print("Matched Patterns:", result["matched_patterns"])