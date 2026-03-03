from src.platform_profile import demo_profile, to_release_payload
from src.policy_validator import validate_release_payload


def test_demo_profile_policy_passes():
    payload = to_release_payload(demo_profile())
    issues = validate_release_payload(payload)
    assert issues == []


def test_policy_fails_without_saml():
    payload = to_release_payload(demo_profile())
    payload["security"]["auth_protocols"] = ["oauth"]
    issues = validate_release_payload(payload)
    assert "SAML support missing" in issues
