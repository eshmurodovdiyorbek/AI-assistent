from backend.schemas.integration import IntegrationDecision


def test_integration_decision():
    decision = IntegrationDecision(
        platform="github",
        action="get_repositories",
        parameters={},
        requires_connection=True
    )

    assert decision.platform == "github"
    assert decision.action == "get_repositories"
    assert decision.requires_connection is True