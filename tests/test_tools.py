from unittest.mock import patch, MagicMock

from warden_agent.tools import run_shell_command, read_file, write_file, fetch_url


def test_run_shell_command_success():
    output = run_shell_command("echo hello")
    assert "hello" in output


def test_run_shell_command_invalid():
    output = run_shell_command("this_command_does_not_exist_xyz")
    assert "stderr" in output or "Error" in output


def test_read_file_success(tmp_path):
    file_path = tmp_path / "sample.txt"
    file_path.write_text("Hello, agent!")
    assert read_file(str(file_path)) == "Hello, agent!"


def test_read_file_missing():
    assert "Error" in read_file("/nonexistent/path/file.txt")


def test_write_file_success(tmp_path):
    file_path = tmp_path / "output.txt"
    result = write_file(str(file_path), "test content")
    assert "Successfully" in result
    assert file_path.read_text() == "test content"


def test_write_file_invalid_path():
    assert "Error" in write_file("/nonexistent_dir_xyz/output.txt", "test")


def test_fetch_url_success():
    mock_response = MagicMock()
    mock_response.text = "Hello from the web"
    mock_response.raise_for_status = MagicMock()

    with patch("warden_agent.tools.requests.get", return_value=mock_response):
        assert fetch_url("https://example.com") == "Hello from the web"


def test_fetch_url_error():
    with patch("warden_agent.tools.requests.get", side_effect=Exception("network down")):
        assert "Error" in fetch_url("https://example.com")
