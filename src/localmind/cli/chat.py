import typer
from rich.console import Console
from rich.live import Live
from rich.panel import Panel
from rich.layout import Layout
from localmind.core.engine import RAGOrchestrationEngine

console = Console()

def run_chat(model: str = typer.Option("deepseek-r1:8b", help="Select active Ollama model")):
    """Initiate an interactive, zero-network private conversation loop."""
    console.print(f"[bold green]Starting LocalMind Secure Chat Console Engine...[/bold green]")
    console.print(f"[dim]Running model: {model} | Air-Gapped Mode Active[/dim]\n")
    
    engine = RAGOrchestrationEngine(model_name=model)
    
    while True:
        try:
            query = console.input("\n[bold cyan]👤 User >>> [/bold cyan]")
            if query.strip().lower() in ["exit", "quit", "q"]:
                console.print("[yellow]Shutting down local session...[/yellow]")
                break
                
            # Initialize streaming components
            reasoning_buffer = ""
            response_buffer = ""
            in_thinking_mode = False
            
            # Setup interactive Live display layout
            layout = Layout()
            layout.split_column(
                Layout(name="thought_box", size=10),
                Layout(name="answer_box")
            )
            
            with Live(layout, refresh_per_second=10, screen=False) as live_display:
                # Execute engine
                for token in engine.execute_rag_pipeline(query):
                    # Handle thinking blocks
                    if "<think>" in token or token.strip() == "<think>":
                        in_thinking_mode = True
                        token = token.replace("<think>", "")
                        
                    if "</think>" in token or token.strip() == "</think>":
                        in_thinking_mode = False
                        token = token.replace("</think>", "")
                        
                    if in_thinking_mode:
                        reasoning_buffer += token
                    else:
                        response_buffer += token
                    
                    # Update layouts in real-time
                    layout["thought_box"].update(
                        Panel(
                            reasoning_buffer.strip(),
                            title="🧠 LocalMind Internal Reasoning Trace (Active)",
                            border_style="yellow"
                        )
                    )
                    layout["answer_box"].update(
                        Panel(
                            response_buffer.strip(),
                            title="🤖 Offline Contextual Response",
                            border_style="green"
                        )
                    )
                    
            # Freeze the final panels cleanly on stdout
            console.print("\n" + "─" * 60 + "\n")
            
        except KeyboardInterrupt:
            console.print("\n[yellow]Interrupted by User. Exiting CLI...[/yellow]")
            break
        except Exception as e:
            console.print(f"\n[bold red]System Error Encountered:[/bold red] {e}")