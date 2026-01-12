# ollama

Runs Ollama in a Docker container, binds it to localhost, and pulls required models. This one is the heavy lifter.

## Defaults
- `ollama_image`: Container image for Ollama.
- `ollama_host` / `ollama_port`: Bind settings for the Ollama API.
- `ollama_models`: Models to pull locally.
