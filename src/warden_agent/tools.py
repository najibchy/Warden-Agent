import subprocess
import requests


def run_shell_command(command: str) -> str:
    """Execute a shell command on the local machine and return its output.

    Args:
        command: The shell command to execute.

    Returns:
        The combined stdout and stderr output of the command.
    """
    try:
        result = subprocess.run(
            command, shell=True, capture_output=True, text=True, timeout=30
        )
        output = result.stdout
        if result.stderr:
            output += f"\n[stderr]: {result.stderr}"
        return output.strip() or "(command produced no output)"
    except subprocess.TimeoutExpired:
        return "Error: command timed out after 30 seconds"
    except Exception as e:
        return f"Error running command: {e}"


def read_file(path: str) -> str:
    """Read and return the contents of a text file.

    Args:
        path: The file path to read.

    Returns:
        The file's text contents, or an error message.
    """
    try:
        with open(path, "r") as f:
            return f.read()
    except Exception as e:
        return f"Error reading file: {e}"


def write_file(path: str, content: str) -> str:
    """Write text content to a file, overwriting it if it exists.

    Args:
        path: The file path to write to.
        content: The text content to write.

    Returns:
        A success message or an error message.
    """
    try:
        with open(path, "w") as f:
            f.write(content)
        return f"Successfully wrote {len(content)} characters to {path}"
    except Exception as e:
        return f"Error writing file: {e}"


def fetch_url(url: str) -> str:
    """Fetch the text content of a web page.

    Args:
        url: The URL to fetch.

    Returns:
        The page's text content (truncated), or an error message.
    """
    try:
        response = requests.get(url, timeout=15)
        response.raise_for_status()
        text = response.text
        return text[:3000] + ("...[truncated]" if len(text) > 3000 else "")
    except Exception as e:
        return f"Error fetching URL: {e}"


TOOLS = [run_shell_command, read_file, write_file, fetch_url]
