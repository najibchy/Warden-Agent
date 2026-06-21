from unittest.mock import patch, MagicMock
import pytest

from cli_ai_agent.agent import Agent


def make_mock_response(text="", function_calls=None):
    response = MagicMock()
    response.text = text
    response.function_calls = function_calls or []
    return response


@pytest.fixture
def mock_chat(monkeypatch):
    """Patch genai.Client so no real API calls happen."""
    monkeypatch.setenv("GEMINI_API_KEY", "fake-key-for-tests")
    chat = MagicMock()
    client_instance = MagicMock()
    client_instance.chats.create.return_value = chat

    with patch("cli_ai_agent.agent.genai.Client", return_value=client_instance):
        yield chat


def test_agent_requires_api_key(monkeypatch):
    monkeypatch.delenv("GEMINI_API_KEY", raising=False)
    with pytest.raises(ValueError, match="GEMINI_API_KEY"):
        Agent()


def test_agent_simple_response(mock_chat):
    mock_chat.send_message.return_value = make_mock_response(text="Hello there!")
    agent = Agent()
    assert agent.send("hi") == "Hello there!"


def test_agent_executes_read_only_tool(mock_chat):
    tool_call = MagicMock()
    tool_call.name = "read_file"
    tool_call.args = {"path": "nonexistent_file_for_test.txt"}

    mock_chat.send_message.side_effect = [
        make_mock_response(function_calls=[tool_call]),
        make_mock_response(text="Final answer"),
    ]

    agent = Agent()
    reply = agent.send("read a file")

    assert reply == "Final answer"
    assert mock_chat.send_message.call_count == 2


def test_agent_declines_destructive_tool(mock_chat, monkeypatch):
    monkeypatch.setattr("builtins.input", lambda _: "n")

    tool_call = MagicMock()
    tool_call.name = "write_file"
    tool_call.args = {"path": "test.txt", "content": "data"}

    mock_chat.send_message.side_effect = [
        make_mock_response(function_calls=[tool_call]),
        make_mock_response(text="Okay, I won't write the file."),
    ]

    agent = Agent()
    reply = agent.send("write a file")

    assert reply == "Okay, I won't write the file."
    sent_parts = mock_chat.send_message.call_args_list[1][0][0]
    sent_result = sent_parts[0].function_response.response["result"]
    assert "declined" in sent_result
