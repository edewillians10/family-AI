# Repository Guidelines

## Project Structure & Module Organization
- `inventories/`, `group_vars/`, `host_vars/`: where the inventory and configs live, boring but super needed.
- `playbooks/`: main playbooks, usually you run `playbooks/site.yml` and hope for no drama.
- `roles/`: each role has `defaults/`, `tasks/`, `handlers/`, plus templates when needed.
- `roles/rag_backend/files/rag_backend/`: the FastAPI app source that get copied into runtime, so it stays consistent.

## Build, Test, and Development Commands
- `ansible-playbook -i inventories/hosts.ini playbooks/site.yml`: deploys everything, the big red button.
- `ansible-playbook -i inventories/hosts.ini playbooks/site.yml --check --diff`: shows what would change, like a preview, less scary.
- `ansible-playbook -i inventories/hosts.ini playbooks/site.yml --tags <role>`: run only one role (example: `--tags open_webui`) for tiny fixes.

## Coding Style & Naming Conventions
- YAML is 2-space indent, no tabs, or Ansible will be upset.
- Variables are `snake_case` (see `group_vars/all.yml`) and try keep it consistent pls.
- Templates use Jinja2, example `{{ rag_backend_port }}` and friends.
- Role names and tags should match (role `open_webui` uses tag `open_webui`), keep simple.

## Testing Guidelines
- There is no fancy test framework, so we do old school.
- Run `--check --diff` first, then do real deploy on staging if possible.
- If you touch the RAG backend, make sure the container starts and `/ingest` answers, or we all cry.

## Commit & Pull Request Guidelines
- Repo has no commit history yet, so rules are kind of freestyle for now.
- Use short imperative commits, maybe with scope like `open_webui: add env template`.
- PR should say target host, what changed, and any runtime settings (ports, paths, firewall).

## Security & Configuration Tips
- Runtime data is under `family_ai_runtime_root` (default `/opt/familyLS-AI`), keep it far from repo.
- If you want offline mode after setup, set `family_ai_allow_outbound_internet: false` (dont forget images/models first).
