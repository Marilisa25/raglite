# RAGlite

Applicazione RAG (Retrieval-Augmented Generation) costruita con
Flask, SQLite e numpy.

## Setup

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -e ".[dev]"

> Il blocco di codice nel README va chiuso con tre backtick su una riga a sé.

### 5.2 `.gitignore`

Crea il file `.gitignore` nella cartella radice. Questo file dice a git quali file e cartelle ignorare completamente:

```gitignore
# Ambiente virtuale Python
.venv/

# Dati locali (DB SQLite e configurazione privata con eventuali token)
instance/

# File compilati Python — generati automaticamente, non fanno parte del codice
__pycache__/
*.pyc
*.pyo
*.pyd

# Metadati del pacchetto generati da pip install -e .
*.egg-info/
dist/
build/

# Impostazioni editor (opzionale — alcuni preferiscono versionarle)
.vscode/

# Variabili d'ambiente con segreti
.env
