import typer
from datetime import datetime
from .agent import Agent
from . import storage

app = typer.Typer(help="CLI AI Agent — general purpose automation assistant")


@app.command()
def chat(resume: bool = typer.Option(False, help="Resume the most recent conversation")):
    """Start an interactive chat session with the agent."""
    resume_history = None
    session_id = storage.new_session_id()

    if resume:
        latest = storage.latest_session_id()
        if latest:
            resume_history = storage.load_session(latest)
            session_id = latest
            typer.echo(f"Resuming session {latest} ({len(resume_history)} messages)\n")
        else:
            typer.echo("No previous session found — starting fresh.\n")

    agent = Agent(resume_history=resume_history)
    typer.echo("Agent started. Type 'exit' or 'quit' to stop.\n")

    while True:
        user_input = typer.prompt("You").strip()
        if user_input.lower() in ("exit", "quit"):
            typer.echo("Goodbye!")
            break
        if not user_input:
            continue
        reply = agent.send(user_input)
        typer.echo(f"Agent: {reply}\n")
        storage.save_session(session_id, agent.get_history())


@app.command()
def run(task: str):
    """Run a single one-off task and exit."""
    agent = Agent()
    reply = agent.send(task)
    typer.echo(reply)
    storage.save_session(storage.new_session_id(), agent.get_history())


@app.command()
def history():
    """List past conversation sessions, newest first."""
    sessions = storage.list_sessions()
    if not sessions:
        typer.echo("No saved sessions yet.")
        return
    for s in sessions:
        try:
            dt = datetime.strptime(s, "%Y%m%d_%H%M%S")
            label = dt.strftime("%Y-%m-%d %H:%M:%S")
        except ValueError:
            label = s
        typer.echo(f"{label}   (id: {s})")


if __name__ == "__main__":
    app()
