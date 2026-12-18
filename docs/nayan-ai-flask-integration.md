# Nayan AI — Flask integration (Phase 2)

Phase 2 connects the Phase 1 provider router to the existing Flask chatbot.

## Provider selection

The web interface now offers:
- **Gemini (Cloud):** retains the existing Gemini chat session, model picker, and model-specific conversation history.
- **Ollama (Local):** sends prompts to the local Ollama service using the configured model. It maintains a separate conversation history.

Switching providers preserves each provider's in-memory conversation history. The existing save/load feature also stores which provider/model was used, so saved Ollama conversations reopen with Ollama selected.

## Configuration

Add these optional settings to your local `.env` file:

```dotenv
NAYAN_OLLAMA_MODEL=qwen2.5:1.5b
NAYAN_OLLAMA_BASE_URL=http://127.0.0.1:11434
```

The defaults match the lightweight Qwen model used during development. Ensure Ollama is running and the model is available locally:

```powershell
ollama list
ollama run qwen2.5:1.5b
```

No additional Python dependency is required for Ollama calls; the provider uses Python's standard-library HTTP client.

## Privacy and fallback behavior

The Flask integration deliberately uses the selected provider only. When **Ollama (Local)** is selected, the router is constructed with no cloud provider. If Ollama is unavailable, the request returns an error; it is **not** silently forwarded to Gemini. This differs from the general Phase 1 hybrid fallback example and is intentional for predictable local privacy.

Gemini remains the default provider for existing users, so the current app behavior is preserved unless the user explicitly switches to Ollama.

## API additions

- `GET /api/providers` — list configured provider choices.
- `POST /api/provider` with `{"provider":"gemini"}` or `{"provider":"ollama"}` — switch the active provider and return its history.
- `GET /api/status` now includes the selected provider and active provider model.

Existing chat, code-analysis, Gemini model switching, save/load, and clear endpoints remain available.

## Tests

Run the routing and Flask integration tests:

```powershell
python -m unittest -v tests.test_nayan_ai_router tests.test_nayan_ai_web_integration
```

Run the existing web and conversation-store tests as regression checks:

```powershell
python -m unittest -v test_web_app test_conversation_store
```

The integration tests mock model calls; a separate manual smoke test with Ollama running is still required to verify the local model on the target computer.
