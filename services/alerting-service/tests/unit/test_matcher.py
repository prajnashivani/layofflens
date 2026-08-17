from alerting_service.rules.matcher import WatchRule, matches_rule


def test_matches_high_confidence() -> None:
    rule = WatchRule(name="test", min_confidence=0.7)
    assert matches_rule({"confidence_score": 0.8, "employer_name": "Acme"}, rule)


def test_rejects_low_confidence() -> None:
    rule = WatchRule(name="test", min_confidence=0.9)
    assert not matches_rule({"confidence_score": 0.5}, rule)
