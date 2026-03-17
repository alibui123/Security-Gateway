from presidio_analyzer import AnalyzerEngine, PatternRecognizer, Pattern
from presidio_anonymizer import AnonymizerEngine

class PIIDetector:

    def __init__(self):

       
        self.analyzer = AnalyzerEngine()

      
        self.anonymizer = AnonymizerEngine()

        # Customization
        student_id_pattern = Pattern(
            name="student_id_pattern",
            regex=r"\b\d{2}-\d{6}-\d{3}\b",
            score=0.85
        )

        student_id_recognizer = PatternRecognizer(
            supported_entity="STUDENT_ID",
            patterns=[student_id_pattern]
        )

        self.analyzer.registry.add_recognizer(student_id_recognizer)

        # Gender recognizer (deny-list based)
        gender_recognizer = PatternRecognizer(
            supported_entity="GENDER",
            deny_list=["male", "female", "non-binary", "nonbinary", "transgender",
                       "gender fluid", "genderqueer", "agender", "man", "woman",
                       "boy", "girl", "he/him", "she/her", "they/them"]
        )

        self.analyzer.registry.add_recognizer(gender_recognizer)

        # API Key recognizer (common formats)
        api_key_pattern = Pattern(
            name="api_key_pattern",
            regex=r"\b(?:sk|pk|api|key|token)[-_]?[A-Za-z0-9]{20,45}\b",
            score=0.9
        )

        # Generic high-entropy key pattern (e.g. OpenAI, AWS, GitHub tokens)
        generic_key_pattern = Pattern(
            name="generic_key_pattern",
            regex=r"\b[A-Za-z0-9_\-]{32,64}\b",
            score=0.6
        )

        api_key_recognizer = PatternRecognizer(
            supported_entity="API_KEY",
            patterns=[api_key_pattern, generic_key_pattern]
        )

        self.analyzer.registry.add_recognizer(api_key_recognizer)


    def detect_and_anonymize(self, text):

        # Detect PII entities
        results = self.analyzer.analyze(
            text=text,
            entities=None,
            language="en"
        )

        # Anonymize detected entities
        anonymized_text = self.anonymizer.anonymize(
            text=text,
            analyzer_results=results
        )

        return {
            "original_text": text,
            "anonymized_text": anonymized_text.text,
            "detected_entities": [
                {
                    "entity_type": r.entity_type,
                    "start": r.start,
                    "end": r.end,
                    "score": r.score
                }
                for r in results
            ]
        }


if __name__ == "__main__":

    detector = PIIDetector()

    user_input = input("Enter text: ")

    result = detector.detect_and_anonymize(user_input)

    print("\nOriginal Text:")
    print(result["original_text"])

    print("\nAnonymized Text:")
    print(result["anonymized_text"])

    print("\nDetected Entities:")
    for entity in result["detected_entities"]:
        print(entity)