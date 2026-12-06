from buddy.config import load_settings


def test_reads_values_from_env():
    s = load_settings({
        "GEMINI_API_KEY": "k",
        "GEMINI_CHAT_MODEL": "chat-x",
        "GEMINI_EMBED_MODEL": "embed-x",
        "SIMILARITY_THRESHOLD": "0.5",
    })
    assert s.gemini_api_key == "k"
    assert s.chat_model == "chat-x"
    assert s.embed_model == "embed-x"
    assert s.threshold == 0.5


def test_threshold_defaults_to_0_35():
    assert load_settings({"GEMINI_API_KEY": "k"}).threshold == 0.35


def test_key_never_in_repr():
    s = load_settings({"GEMINI_API_KEY": "super-secret-value"})
    assert "super-secret-value" not in repr(s)
    assert "super-secret-value" not in str(s)
