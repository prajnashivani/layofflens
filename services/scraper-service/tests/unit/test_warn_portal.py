from scraper_service.collectors.warn_portal import parse_warn_portal_payload


def test_parse_warn_portal_payload() -> None:
    record = parse_warn_portal_payload(
        {"employer_name": "Acme", "state": "NY", "employee_count": 50}
    )
    assert record.employer_name == "Acme"
    assert record.state == "NY"
    assert record.employee_count == 50
