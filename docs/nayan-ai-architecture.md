# Nayan AI — Hybrid Architecture (Phase 1)

Nayan AI is the model-routing and orchestration layer for the existing AI Chatbot. It is not a new foundation model trained from scratch. It combines hosted models with an optional local model and provides one interface for choosing between them.

## Phase 1 scope

- Cloud provider: adapt an existing Gemini chat session.
- Local provider: call an Ollama model through its local HTTP API.
- Router: support cloud_first and local_first strategies.
- Fallback: try the second configured provider if the first provider fails.
- Tests: exercise routing and fallback without API credentials or a running local model.

## Prepare a local model

1. Install Ollama from https://ollama.com/.
2. Start the Ollama service.
3. Pull a model supported by your machine, for example: ollama pull llama3.2.
4. Keep Ollama listening on http://127.0.0.1:11434 unless configured otherwise.

The Ollama provider uses only the Python standard library. Existing Gemini requirements remain unchanged.

## Using the router

~~~python
from nayan_ai import NayanAIRouter
from nayan_ai.providers import GeminiChatProvider, OllamaChatProvider

cloud = GeminiChatProvider(existing_gemini_chat)
local = OllamaChatProvider(model="llama3.2")
router = NayanAIRouter(cloud, local, strategy="cloud_first")
answer = router.generate("Explain Python decorators.")
~~~

Use local_first when local processing should be preferred. If local inference fails and a cloud fallback is configured, the prompt may be sent to Gemini. Sensitive prompts should use only a local provider or disable cloud fallback.

## Next phases

1. Integrate the router into the Flask and command-line chat flows.
2. Add environment-based provider selection and health/status reporting.
3. Add persistent, user-controlled long-term memory.
4. Add retrieval-augmented generation (RAG) for user-provided documents.
5. Add evaluation tests and optional fine-tuning only if a suitable dataset and measurable objective justify it.

Fine-tuning is a later optimization, not a prerequisite for hybrid routing.
