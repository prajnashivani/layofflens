from normalization_service.validators.required_fields import validate_raw_record


def test_validate_missing_fields() -> None:
    errors = validate_raw_record({"employer_name": "Acme"})
    assert "source" in errors
    assert "scraped_at" in errors
