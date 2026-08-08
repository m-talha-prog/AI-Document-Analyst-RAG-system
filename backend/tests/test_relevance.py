from app.core.config import get_settings

def test_relevance_threshold_is_configurable():
    assert get_settings().relevance_threshold > 0
