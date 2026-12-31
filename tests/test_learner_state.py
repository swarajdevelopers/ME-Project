from src.learner_state import LearnerState, recommendation

def test_mastery_and_level_update():
    s = LearnerState()
    s.update_from_quiz(5, 5)
    assert s.mastery == 30.0
    assert s.level == "Beginner"

def test_recommendation_available():
    assert "fundamentals" in recommendation(LearnerState()).lower()
