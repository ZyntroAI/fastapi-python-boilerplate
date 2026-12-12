from app.gateway.retry_policy import classify_failure, decide_retry


def test_transient_timeout_can_retry():
    cls = classify_failure("connection timeout")
    assert cls.is_transient
    assert not cls.requires_manual_intervention
    decision = decide_retry(cls, attempt=1)
    assert decision.should_retry


def test_permanent_invalid_argument_stops():
    cls = classify_failure("invalid argument: missing field")
    assert cls.is_permanent
    decision = decide_retry(cls, attempt=1)
    assert not decision.should_retry
    assert decision.final_failure


def test_permission_denied_never_retries():
    cls = classify_failure("permission denied")
    assert cls.requires_manual_intervention
    decision = decide_retry(cls, attempt=1)
    assert not decision.should_retry
    assert decision.final_failure
