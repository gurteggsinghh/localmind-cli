# LocalMind-CLI

`LocalMind-CLI` is a high-performance, developer-first command-line interface and background service that empowers engineers, security-conscious enterprises, and privacy advocates to build a 100% offline knowledge base. It indexes local documentation, codebases, and files into a local vector database, running advanced reasoning pipelines via distilled Small Language Models (SLMs) with **zero external network requests, zero API usage costs, and complete privacy compliance**.

```
┌────────────────────────────────────────────────────────────────────────┐
│                          LOCALMIND-CLI RUNTIME                         │
│                                                                        │
│  ┌──────────────┐      ┌───────────────┐      ┌─────────────────────┐  │
│  │ Local Files  │ ───> │ Local Ingest  │ ───> │  ChromaDB Embedded  │  │
│  │ (PDF/MD/TXT) │      │ (Text Split)  │      │ (nomic-embed-text)  │  │
│  └──────────────┘      └───────────────┘      └──────────┬──────────┘  │
│                                                          │             │
│  ┌──────────────┐      ┌───────────────┐                 │             │
│  │ Terminal UI  │ <─── │ Ollama Engine │ <───────────────┘             │
│  │ (Rich/Typer) │      │ (DeepSeek-R1) │ (Contextual Chunk Injection)  │
│  └──────────────┘      └───────────────┘                               │
└────────────────────────────────────────────────────────────────────────┘
```

---

## Features

- **100% Air-Gapped & Private:** Zero network requests during data ingestion, vector embedding, and inference. Perfect for HIPAA, GDPR, and SOC 2 compliant workflows.
- **Local Embedding & Vector Search:** Powered by local Ollama instances (`nomic-embed-text`) and an embedded ChromaDB persistence engine (`~/.localmind/db/`).
- **Chain-of-Thought Visualization:** Real-time stream parsing for reasoning models (like `deepseek-r1:8b`) that cleanly separates intermediate thoughts inside interactive two-panel Rich terminal UI components.
- **Multi-Format Document Parsing:** Native ingestion for Markdown (`.md`), Plain Text (`.txt`), Adobe PDF (`.pdf`), and Microsoft Word (`.docx`) files.
- **Zero SaaS Dependencies:** No LangChain, no LlamaIndex, no heavy orchestrators—just lean, high-speed Python code interacting directly with local infrastructure.

---

## Prerequisites & System Requirements

1. **Python 3.11+** installed on your host system.
2. **Ollama Daemon** installed and running locally:
   ```bash
   curl -fsSL https://ollama.com/install.sh | sh
   ollama serve
   ```
3. **Required Local Models Downloaded:**
   ```bash
   ollama pull deepseek-r1:8b
   ollama pull nomic-embed-text
   ```

---

## Installation

Clone the repository and install dependencies using Poetry:

```bash
git clone https://github.com/your-org/localmind-cli.git
cd localmind-cli

# Install dependencies and local command bindings
poetry install
```

Alternatively, build and install the distribution wheel:
```bash
poetry build
pip install dist/localmind_cli-0.1.0-py3-none-any.whl
```

---

## Usage Instructions

### 1. Verify System Status
Check your local Ollama daemon connection, hardware readiness, and installed models:
```bash
localmind status
```

### 2. Ingest Local Documents
Recursively scan a directory (e.g., your project docs, notes, or manuals) and index them into the local vector cache:
```bash
localmind ingest /path/to/your/documents
```

### 3. Start Secure Interactive Chat
Launch the private reasoning agent interface:
```bash
localmind chat --model deepseek-r1:8b
```
Type your queries interactively. The interface will display the model's internal thinking trace (CoT) in the top panel and its grounded answer in the main body. Type `exit` or `quit` to close the session.

---

## Configuration

Default runtime flags and parameters can be adjusted in `config.default.yaml` or overridden via CLI flags.

---

## Testing

Run the integration and unit test suites locally via pytest:
```bash
poetry run pytest tests/
```

---

## License

Confidential / Developer Tooling. Unauthorized distribution prohibited.