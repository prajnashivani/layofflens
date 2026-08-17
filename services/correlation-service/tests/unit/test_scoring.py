from correlation_service.scoring.confidence import score_confidence


def test_single_source_score() -> None:
    assert score_confidence({"warn_portal"}) == 0.5


def test_multi_source_score_capped_at_one() -> None:
    score = score_confidence({"warn_portal", "career_page", "press"})
    assert score == 1.0
