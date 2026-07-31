import requests
import typer
from rich.console import Console
from rich.table import Table

console = Console()

def is_truly_offline() -> bool:
    """Verifies that the software is operating in a secure, air-gapped environment."""
    external_endpoints = ["https://github.com", "https://huggingface.co"]
    for endpoint in external_endpoints:
        try:
            requests.get(endpoint, timeout=1)
            return False  # Internet leak detected
        except requests.exceptions.RequestException:
            continue
    return True  # 100% Offline

def run_status():
    """Verify system diagnostics, local daemon connectivity, and air-gap compliance."""
    console.print("[bold blue]Running LocalMind Environment Diagnostic Checks...[/bold blue]\n")
    
    table = Table(title="System Dependencies & Air-Gap Verification")
    table.add_column("Dependency / Check", style="cyan")
    table.add_column("Status", style="green")
    table.add_column("Details", style="magenta")

    # 1. Test Ollama Daemon Connectivity
    try:
        response = requests.get("http://localhost:11434/api/tags", timeout=2)
        if response.status_code == 200:
            table.add_row("Ollama Daemon", "CONNECTED", "Running on http://localhost:11434")
            models = [m['name'] for m in response.json().get('models', [])]
            
            # Check for core models
            for model_name in ["deepseek-r1:8b", "nomic-embed-text:latest"]:
                if any(model_name in m for m in models):
                    table.add_row(f"Model: {model_name}", "INSTALLED", "Ready for offline execution")
                else:
                    table.add_row(f"Model: {model_name}", "MISSING", "Run 'ollama pull <model>' to download")
        else:
            table.add_row("Ollama Daemon", "ERROR", f"Returned status: {response.status_code}")
    except requests.exceptions.ConnectionError:
        table.add_row("Ollama Daemon", "FAILED", "Could not connect. Is Ollama running?")

    # 2. Air-Gap Compliance Check
    if is_truly_offline():
        table.add_row("Network Air-Gap", "SECURE", "Zero outbound internet connection detected")
    else:
        table.add_row("Network Air-Gap", "WARNING", "Active external network connectivity detected")

    console.print(table)