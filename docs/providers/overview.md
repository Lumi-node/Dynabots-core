# LLM Providers Overview

DynaBots provides unified access to multiple LLM services through the `LLMProvider` protocol.

---

## Comparison

| Provider | Runs | Needs |
|----------|------|-------|
| **Ollama** | On your machine or an Ollama server | `ollama` package and a running server |
| **OpenAI** | OpenAI's API, or Azure OpenAI | `openai` package and an API key |
| **Anthropic** | Anthropic's API | `anthropic` package and an API key |

No latency or cost figures are listed: none were measured for this package.

---

## Quick Start

### Ollama (Local)

```bash
# Install Ollama
curl -fsSL https://ollama.ai/install.sh | sh

# Start Ollama
ollama serve

# In another terminal, pull a model
ollama pull qwen2.5:7b
```

Then in Python:

```python
from dynabots_core.providers import OllamaProvider

llm = OllamaProvider(model="qwen2.5:7b")
response = await llm.complete([...])
```

### OpenAI (Cloud)

```bash
pip install dynabots-core[openai]
export OPENAI_API_KEY="sk-..."
```

```python
from openai import AsyncOpenAI
from dynabots_core.providers import OpenAIProvider

client = AsyncOpenAI()
llm = OpenAIProvider(client, model="gpt-4o")
response = await llm.complete([...])
```

### Anthropic (Cloud)

```bash
pip install dynabots-core[anthropic]
export ANTHROPIC_API_KEY="sk-ant-..."
```

```python
from anthropic import AsyncAnthropic
from dynabots_core.providers import AnthropicProvider

client = AsyncAnthropic()
llm = AnthropicProvider(client, model="claude-opus-5-5")
response = await llm.complete([...])
```

---

## Feature Matrix

What the adapters pass through, read from the code in `packages/core/dynabots_core/providers/`:

| Feature | Ollama | OpenAI | Anthropic |
|---------|--------|--------|-----------|
| Temperature | Yes | Yes | Yes, except models that reject it (see [Anthropic](anthropic.md)) |
| JSON mode | `format="json"` | `response_format` JSON object | No: appends "Respond with valid JSON only." to the system prompt |
| Tool calling | Yes, model-dependent | Yes | Yes |
| Usage counts | Yes | Yes | Yes |
| Streaming, images | Not exposed | Not exposed | Not exposed |

---

## Model Recommendations

### Ollama Models (Local)

- **qwen2.5:72b** - The provider's default
- **qwen2.5:7b** - A small model, used in the examples
- **llama3.1:70b**
- **mixtral:8x22b**
- **codellama:70b**

No comparison of these models was run for this documentation. Any model pulled with
`ollama pull` works.

### OpenAI Models (Cloud)

- **gpt-4o** - The provider's default
- **gpt-4o-mini** - Lower price
- **gpt-3.5-turbo** - Legacy, not recommended

### Anthropic Models (Cloud)

- **claude-opus-5-5** - The provider's default
- **claude-sonnet-5-5** - Lower price than Opus
- **claude-haiku-5-5** - Lowest price of the three

Model IDs are retired over time. The current list is in Anthropic's model documentation.

---

## Switching Providers

One of the key benefits of protocols: swap providers without changing agent code.

```python
# Start with Ollama
llm = OllamaProvider(model="qwen2.5:7b")

# Agent code
async def my_agent_method(self):
    response = await self.llm.complete(messages)
    return response.content

# Later, scale to production
from openai import AsyncOpenAI
from dynabots_core.providers import OpenAIProvider

llm = OpenAIProvider(AsyncOpenAI(), model="gpt-4o")

# Same agent code! Just swap the provider
self.llm = llm
```

---

## Cost Considerations

Ollama costs only your hardware. OpenAI and Anthropic bill per token; see their pricing
pages. Every response carries `usage` token counts (`prompt_tokens`, `completion_tokens`,
`total_tokens`) that you can multiply by the current price.

---

## Environment Setup

### Ollama

```bash
# Download from https://ollama.ai
# Extract and run:
ollama serve

# Test
curl http://localhost:11434
```

### OpenAI

```bash
# Set API key
export OPENAI_API_KEY="sk-..."

# Test
python -c "from openai import AsyncOpenAI; print('OK')"
```

### Anthropic

```bash
# Set API key
export ANTHROPIC_API_KEY="sk-ant-..."

# Test
python -c "from anthropic import AsyncAnthropic; print('OK')"
```

---

## Error Handling

```python
from dynabots_core.providers import OllamaProvider

try:
    llm = OllamaProvider(model="qwen2.5:7b")
    response = await llm.complete(messages)
except ConnectionError:
    print("Ollama service not running")
except Exception as e:
    print(f"LLM error: {e}")
```

---

## Azure OpenAI

Also supported with OpenAI provider:

```python
from openai import AsyncAzureOpenAI
from dynabots_core.providers import OpenAIProvider

client = AsyncAzureOpenAI(
    azure_endpoint="https://my-resource.openai.azure.com",
    api_key="...",
    api_version="2024-02-01",
)

llm = OpenAIProvider(client, model="my-deployment-name")
```

---

## Custom Provider

Implement the `LLMProvider` protocol for your service:

```python
from dynabots_core.protocols.llm import LLMProvider, LLMMessage, LLMResponse

class MyLLMProvider:
    async def complete(
        self,
        messages: list[LLMMessage],
        temperature: float = 0.1,
        max_tokens: int = 2000,
        json_mode: bool = False,
        tools = None,
    ) -> LLMResponse:
        # Call your LLM service
        # Return LLMResponse
        ...
```

See [LLM Provider Protocol](../protocols/llm.md) for details.

---

## See Also

- [Ollama Provider](ollama.md)
- [OpenAI Provider](openai.md)
- [Anthropic Provider](anthropic.md)
- [LLM Protocol](../protocols/llm.md)
