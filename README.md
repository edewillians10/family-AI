# Family AI Offline Deployment

I created this project to start a study about how to orchestrate family documents, feeding everything locally for better visibility and interactivity. Future goal is integrate some Google App Scripts I already have, to also train agents based on family needs.

This repo is the Ansible control code for deploy a private, offline-ish family AI stack on Ubuntu Server 22.04. Runtime data stay in `family_ai_runtime_root` and never mix with the Ansible repo (pls keep it that way).

## Author
- Ede Willians
- LinkedIn: https://www.linkedin.com/in/edewillians/

## Control vs Runtime Separation
- **Control code** live in `/mnt/ackyo/family-ai` (this repo).
- **Runtime data/services** live under `family_ai_runtime_root` (default `/opt/familyLS-AI`).
- Ansible copies the RAG backend source into the runtime root so the runtime stack is self-contained.

## Architecture Overview
- **Ollama** runs on the host and binds to `127.0.0.1`.
- **Open WebUI** runs in Docker and connects to Ollama via `host.docker.internal`.
- **Qdrant** provides the local vector database.
- **RAG Backend** is a FastAPI service with explicit agents for ingestion, memory, and narrative output.

## Agent Responsibilities
- **Orchestrator Agent**: Coordinates ingestion and query flows.
- **Document Ingestion Agent**: Reads documents, chunks text, extracts metadata, detects language (PT/EN), and produces embeddings via Ollama (default `mxbai-embed-large`).
- **Memory/RAG Agent**: Stores embeddings in Qdrant and retrieves relevant chunks.
- **Narrative/Summary Agent**: Generates answers using only retrieved context; refuses to speculate.

## Data Flow
1. Documents go in `{{ family_ai_runtime_root }}/data/documents`.
2. The ingestion endpoint chunks and embeds docs, storing vectors in Qdrant.
3. Queries retrieve relevant chunks and generate responses limited to document context.

## Repository Layout
- `inventories/`, `group_vars/`, `host_vars/`: Inventory and config.
- `playbooks/`: Top-level Ansible playbooks.
- `roles/`: All deployment roles with defaults, tasks, handlers, templates.

## Runtime Layout
```
{{ family_ai_runtime_root }}/
├── data/
│   ├── documents/
│   ├── vector_db/
│   ├── embeddings/
│   └── backups/
├── services/
│   ├── rag_backend/
│   └── agents/
├── logs/
└── configs/
```

## Deploy
1. Edit `inventories/hosts.ini` and the `host_vars/` values.
2. Run:
   ```bash
   ansible-playbook -i inventories/hosts.ini playbooks/site.yml
   ```
3. After done, Open WebUI is on `http://<host>:{{ open_webui_port }}`.

## Add Documents
1. Copy files into `{{ family_ai_runtime_root }}/data/documents`.
2. Trigger ingestion:
   ```bash
   curl -X POST http://127.0.0.1:{{ rag_backend_port }}/ingest -H 'Content-Type: application/json' -d '{"paths": null}'
   ```

## Backup
Back up the whole `{{ family_ai_runtime_root }}/data` directory. The `configs` dir has docker-compose and service config.

## Move to Another VM
1. Copy the `family_ai_runtime_root` directory to the new VM.
2. Update inventory values for the new host.
3. Re-run the playbook to recreate services and firewall rules.

## Notes
- The stack is designed for offline use after initial install (images/models are pulled during setup).
- UFW allows outbound internet by default; set `family_ai_allow_outbound_internet: false` to lock down after setup.
