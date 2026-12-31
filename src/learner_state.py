from dataclasses import dataclass, asdict
from datetime import datetime

@dataclass
class LearnerState:
    learner_name: str = "Student"
    level: str = "Beginner"
    current_topic: str = ""
    mastery: float = 0.0
    attempts: int = 0
    correct: int = 0
    last_activity: str = ""

    def update_from_quiz(self, score: int, total: int):
        self.attempts += 1
        self.correct += score
        pct = (score / total * 100) if total else 0
        # A simple transparent mastery update; replace with validated learner model in research evaluation.
        self.mastery = round(0.7 * self.mastery + 0.3 * pct, 1)
        self.level = "Advanced" if self.mastery >= 80 else "Intermediate" if self.mastery >= 50 else "Beginner"
        self.last_activity = datetime.now().isoformat(timespec="minutes")

    def to_dict(self):
        return asdict(self)

def recommendation(state: LearnerState):
    if state.mastery < 50:
        return "Review the fundamentals, study one short example, then attempt a 5-question quiz."
    if state.mastery < 80:
        return "Practice application-based questions and revisit the concepts you answered incorrectly."
    return "Try a higher-difficulty problem or explain the topic in your own words."
