from src.pipeline_blueprint import build_pipeline_matrix, validate_pipeline_matrix


def test_pipeline_matrix_has_three_providers():
    matrix = build_pipeline_matrix()
    assert set(matrix.keys()) == {"azure_devops", "github_actions", "gitlab_ci"}


def test_pipeline_matrix_has_no_missing_required_stages():
    matrix = build_pipeline_matrix()
    issues = validate_pipeline_matrix(matrix)
    assert issues == []
