import typer
from rich.console import Console
from rich.progress import Progress, SpinnerColumn, TextColumn, BarColumn, TaskProgressColumn
from localmind.services.parser import LocalDocumentParser
from localmind.services.vector_db import LocalVectorDB
from localmind.core.schema import recursive_chunk_text

console = Console()

def run_ingest(directory: str = typer.Argument(..., help="Path to directory containing documents")):
    """Scan and index all local files into the private offline database."""
    console.print(f"[bold cyan]Scanning directory:[/bold cyan] {directory}")
    
    parser = LocalDocumentParser()
    db = LocalVectorDB()
    
    documents = list(parser.scan_directory(directory))
    if not documents:
        console.print("[yellow]No indexable document types found (.txt, .md, .pdf, .docx).[/yellow]")
        raise typer.Exit()
        
    console.print(f"[green]Found {len(documents)} document(s) to process.[/green]")
    
    with Progress(
        SpinnerColumn(),
        TextColumn("[progress.description]{task.description}"),
        BarColumn(),
        TaskProgressColumn(),
        console=console
    ) as progress:
        ingest_task = progress.add_task("[blue]Indexing files...", total=len(documents))
        
        for doc in documents:
            filename = doc.metadata.get("filename", "Unknown")
            progress.update(ingest_task, description=f"[blue]Processing: {filename}")
            
            # Step 1: Chunk text
            chunks = recursive_chunk_text(doc.content)
            
            # Step 2: Prepare records
            records = [{"content": chunk, "source": doc.metadata["source"]} for chunk in chunks]
            
            # Step 3: Embed and store offline
            if records:
                db.insert_chunks(records)
                
            progress.advance(ingest_task)
            
    console.print("[bold green]Success![/bold green] All documents have been secure-indexed.")