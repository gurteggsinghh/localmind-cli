import typer
from localmind.cli import ingest, chat, status

app = typer.Typer(
    name="localmind",
    help="LocalMind: A 100% Offline, Privacy-Compliant Knowledge Engine.",
    add_completion=False,
)

# Attach subcommands
app.command(name="ingest")(ingest.run_ingest)
app.command(name="chat")(chat.run_chat)
app.command(name="status")(status.run_status)

if __name__ == "__main__":
    app()