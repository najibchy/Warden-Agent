from cli_ai_agent import storage


def test_new_session_id_format():
    session_id = storage.new_session_id()
    assert len(session_id) == 15  # YYYYMMDD_HHMMSS
    assert "_" in session_id


def test_save_and_load_session():
    messages = [{"role": "user", "text": "hello"}]
    storage.save_session("test_session", messages)
    assert storage.load_session("test_session") == messages


def test_list_sessions_empty():
    assert storage.list_sessions() == []


def test_list_sessions_and_latest():
    storage.save_session("20260101_000000", [{"role": "user", "text": "a"}])
    storage.save_session("20260102_000000", [{"role": "user", "text": "b"}])
    assert storage.list_sessions() == ["20260102_000000", "20260101_000000"]
    assert storage.latest_session_id() == "20260102_000000"
