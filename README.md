# Engineering RAG

A personal engineering knowledge base powered by RAG (Retrieval-Augmented Generation), OpenAI embeddings, and ChromaDB.

This project allows you to build a private searchable technical memory using Markdown, PDF, and DOCX documents.

Perfect for storing and querying:

- Shell commands
- SQL queries
- Odoo snippets
- PostgreSQL troubleshooting
- DevOps notes
- Technical documentation
- Debugging workflows
- Internal engineering knowledge

---

# Features

- Markdown (`.md`) support
- PDF (`.pdf`) support
- Word (`.docx`) support
- Recursive document indexing
- Automatic reindexing using file hashes
- Chunk-based semantic retrieval
- OpenAI embeddings (`text-embedding-3-small`)
- ChromaDB persistent vector database
- Interactive CLI chat
- Source tracking
- Clean modular architecture

---

# Project Structure

```text
engineering-rag/
│
├── data/
│   ├── chromadb/
│   ├── documents/
│   └── registry/
│
├── src/
│   ├── cli/
│   ├── core/
│   ├── loaders/
│   └── rag/
│
├── .env
├── .env.example
├── requirements.txt
├── README.md
└── main.py
```

---

# Installation

## Clone repository

### SSH

```bash
git clone git@github.com:ChristianMallma/engineering-rag.git
cd engineering-rag
```

### HTTPS

```bash
git clone https://github.com/ChristianMallma/engineering-rag.git
cd engineering-rag
```

---

## Create virtual environment

```bash
python -m venv .venv
```

Activate environment:

### Linux / macOS

```bash
source .venv/bin/activate
```

### Windows

```bash
.venv\Scripts\activate
```

---

## Install dependencies

```bash
pip install -r requirements.txt
```

---

# Environment Variables

Create a `.env` file:

```env
OPENAI_API_KEY=your_openai_api_key
```

---

# Usage

Place your documents inside:

```text
data/documents/
```

Supported formats:

- `.md`
- `.pdf`
- `.docx`

Then run:

```bash
python main.py
```

---

# Recommended Markdown Structure

Markdown works especially well for technical knowledge.

Example:

````markdown
# Restart Odoo Workers

## Command

```bash
sudo systemctl restart odoo
```

## Usage

Restarts Odoo workers in production.

## Notes

- Check logs after restart
- Useful after deployments