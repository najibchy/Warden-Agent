import os
from dotenv import load_dotenv
from google import genai
from google.genai import types

from .tools import TOOLS
from .config import load_config, CONFIG_DIR

SYSTEM_INSTRUCTION = (
    "You are a helpful, general-purpose AI agent running in a command-line "
    "interface. You can run shell commands, read and write files, and fetch "
    "web pages to help the user with tasks and automation. Use tools when "
    "they would help complete the user's request. Keep responses concise "
    "and well-suited for a terminal."
)

DESTRUCTIVE_TOOLS = {"run_shell_command", "write_file"}


class Agent:
    def __init__(self, model: str = None, resume_history: list = None):
        config = load_config()  # also ensures ~/.config/cli-ai-agent exists
        load_dotenv(CONFIG_DIR / ".env")

        api_key = os.getenv("GEMINI_API_KEY")
        if not api_key:
            raise ValueError(
                f"GEMINI_API_KEY not found — add it to {CONFIG_DIR / '.env'}"
            )

        model = model or config["model"]

        self.client = genai.Client(api_key=api_key)
        self.tool_map = {fn.__name__: fn for fn in TOOLS}

        initial_history = None
        if resume_history:
            initial_history = [
                types.Content(role=m["role"], parts=[types.Part(text=m["text"])])
                for m in resume_history
            ]

        self.chat = self.client.chats.create(
            model=model,
            config=types.GenerateContentConfig(
                system_instruction=SYSTEM_INSTRUCTION,
                tools=TOOLS,
                automatic_function_calling=types.AutomaticFunctionCallingConfig(
                    disable=True
                ),
            ),
            history=initial_history,
        )

    def _confirm(self, name: str, args: dict) -> bool:
        print("\n⚠️  The agent wants to perform a potentially destructive action:")
        if name == "run_shell_command":
            print(f"   Command: {args.get('command')}")
        elif name == "write_file":
            content = args.get("content", "")
            preview = content[:200] + ("..." if len(content) > 200 else "")
            print(f"   Write to: {args.get('path')}")
            print(f"   Content preview:\n   {preview}")
        answer = input("   Allow this action? [y/N]: ").strip().lower()
        return answer in ("y", "yes")

    def _execute_tool(self, name: str, args: dict) -> str:
        tool = self.tool_map.get(name)
        if not tool:
            return f"Error: unknown tool '{name}'"
        try:
            return str(tool(**args))
        except Exception as e:
            return f"Error executing {name}: {e}"

    def send(self, message: str) -> str:
        response = self.chat.send_message(message)

        while response.function_calls:
            response_parts = []
            for call in response.function_calls:
                args = dict(call.args)

                if call.name in DESTRUCTIVE_TOOLS:
                    if not self._confirm(call.name, args):
                        result = "User declined to execute this action."
                    else:
                        result = self._execute_tool(call.name, args)
                else:
                    print(f"  -> calling tool: {call.name}({args})")
                    result = self._execute_tool(call.name, args)

                response_parts.append(
                    types.Part(
                        function_response=types.FunctionResponse(
                            name=call.name, response={"result": result}
                        )
                    )
                )
            response = self.chat.send_message(response_parts)

        return response.text

    def get_history(self) -> list:
        messages = []
        for content in self.chat.get_history():
            text = "".join(part.text for part in content.parts if part.text)
            if text:
                messages.append({"role": content.role, "text": text})
        return messages
