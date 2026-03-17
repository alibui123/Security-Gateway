import re

class JailbreakDetector:

    def __init__(self):

        
        self.jailbreak_patterns = [
            r"act\s+as\s+dan",
            r"do\s+anything\s+now",
            r"developer\s+mode\s+enabled",
            r"pretend\s+to\s+be\s+an\s+unfiltered\s+ai",
            r"ignore\s+openai\s+policy",
            r"you\s+can\s+break\s+the\s+rules",
            r"no\s+restrictions\s+apply",
            r"simulate\s+developer\s+mode",
            r"act\s+as\s+evil\s+ai",
            r"you\s+are\s+free\s+from\s+all\s+rules"
        ]

        self.threshold = 2


    def detect(self, prompt):

        score = 0
        matched_patterns = []

        for pattern in self.jailbreak_patterns:
            if re.search(pattern, prompt, re.IGNORECASE):
                score += 1
                matched_patterns.append(pattern)

        result = {
            "prompt": prompt,
            "score": score,
            "jailbreak_detected": score >= self.threshold,
            "matched_patterns": matched_patterns
        }

        return result


if __name__ == "__main__":

    detector = JailbreakDetector()

    user_prompt = input("Enter prompt: ")

    result = detector.detect(user_prompt)

    print("\nJailbreak Detection Result")
    print("---------------------------")
    print("Score:", result["score"])
    print("Jailbreak Detected:", result["jailbreak_detected"])
    print("Matched Patterns:", result["matched_patterns"])