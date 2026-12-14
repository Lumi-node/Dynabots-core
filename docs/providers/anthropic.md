# Anthropic Provider

Adapter for Anthropic's Claude models, using the `anthropic` package's async client.

---

## Installation

```bash
pip install dynabots-core[anthropic]
```

---

## Setup

### API Key

```bash
# Get your API key from https://console.anthropic.com
export ANTHROPIC_API_KEY="sk-ant-..."
```

---

## Usage

### Basic

```python
from anthropic import AsyncAnthropic
from dynabots_core.providers import AnthropicProvider
from dynabots_core import LLMMessage

client = AsyncAnthropic()  # Uses ANTHROPIC_API_KEY env var
llm = AnthropicProvider(client, model="claude-opus-5-5")

response = await llm.complete([
    LLMMessage(role="user", content="What is 2+2?"),
])

print(response.content)  # "4"
```

### Custom API Key

```python
client = AsyncAnthropic(api_key="sk-ant-...")
llm = AnthropicProvider(client, model="claude-opus-5-5")
```

---

## Features

### Temperature

```python
response = await llm.complete(messages, temperature=0.9)
```

The Claude 5 family and Opus 4.7 and 4.8 reject sampling parameters, so the provider leaves
`temperature` out of the request for those models, including the default `claude-opus-5-5`.
It is sent to older models that accept it.

### Max Tokens

Limit response length:

```python
response = await llm.complete(
    messages,
    max_tokens=1000
)
```

### System Prompt

Include system instructions:

```python
response = await llm.complete([
    LLMMessage(role="system", content="You are an expert analyst."),
    LLMMessage(role="user", content="Analyze this data..."),
])
```

### Tool Calling

Function calling support:

```python
from dynabots_core.protocols.llm import ToolDefinition

tools = [
    ToolDefinition(
        name="calculate",
        description="Perform mathematical calculations",
        parameters={
            "type": "object",
            "properties": {
                "expression": {"type": "string"}
            },
            "required": ["expression"]
        }
    )
]

response = await llm.complete(
    messages=[
        LLMMessage(role="user", content="What is 123 + 456?")
    ],
    tools=tools
)

if response.tool_calls:
    for call in response.tool_calls:
        print(f"Tool: {call['function']['name']}")
        print(f"Args: {call['function']['arguments']}")
```

---

## Model Selection

### Model IDs

`AnthropicProvider` defaults to `claude-opus-5-5`. Other IDs that were current when this page
was written:

- **claude-opus-5-5** - The default
- **claude-sonnet-5-5** - Lower price than Opus
- **claude-haiku-5-5** - Lowest price of the three

Anthropic retires model IDs over time, so check its model documentation for the current list.
The provider does not validate the ID; an unknown or retired ID fails when the API is called.

```python
llm = AnthropicProvider(client)                              # claude-opus-5-5
llm = AnthropicProvider(client, model="claude-sonnet-5-5")   # lower price
llm = AnthropicProvider(client, model="claude-haiku-5-5")    # lowest price
```

---

## Long Context

The provider passes the messages through unchanged and does not truncate them. The context
window depends on the model; see Anthropic's model documentation.

---

## Protocol Definition

::: dynabots_core.providers.anthropic.AnthropicProvider

---

## Cost Optimization

### Model Selection

```python
# Lowest price
llm = AnthropicProvider(client, model="claude-haiku-5-5")

# Middle
llm = AnthropicProvider(client, model="claude-sonnet-5-5")

# Default
llm = AnthropicProvider(client, model="claude-opus-5-5")
```

Prices are on Anthropic's pricing page and change; none are listed here.

### Token Limits

```python
# Keep responses short to save money
response = await llm.complete(
    messages,
    max_tokens=500  # Limited response
)
```

---

## Error Handling

```python
try:
    response = await llm.complete(messages)
except Exception as e:
    if "invalid_request_error" in str(type(e)):
        print("Check message format")
    elif "authentication_error" in str(type(e)):
        print("Check API key")
    else:
        print(f"Error: {e}")
```

---

## Usage Statistics

Anthropic provides token usage:

```python
response = await llm.complete(messages)

print(response.usage)
# {
#     "prompt_tokens": 100,
#     "completion_tokens": 50,
#     "total_tokens": 150
# }
```

---

## Common Issues

### Invalid API Key

```
Error: Invalid API key
```

**Solution**: Check your API key:

```bash
echo $ANTHROPIC_API_KEY
```

Get a new key from [Anthropic console](https://console.anthropic.com).

### Quota Exceeded

```
Error: You exceeded your quota
```

**Solution**: Check usage at [Anthropic console](https://console.anthropic.com/account/billing/overview).

### Message Too Long

```
Error: Message is too long
```

**Solution**: Claude has a max input/output tokens. Reduce context or response limit:

```python
response = await llm.complete(
    messages,
    max_tokens=1000  # Be explicit
)
```

---

## Tips

1. **System prompts**: Use them to set behavior and context.
2. **Long context**: Check the model's context window before sending large documents.
3. **JSON mode**: No native JSON mode, use structured prompts.
4. **Tool calling**: Works well with Claude—models are good at planning.

---

## See Also

- [Provider Overview](overview.md)
- [LLM Protocol](../protocols/llm.md)
- [Anthropic Docs](https://docs.anthropic.com)
