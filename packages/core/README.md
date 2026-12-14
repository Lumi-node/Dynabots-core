# dynabots-core

dynabots-core is a small Python package of shared interfaces for AI agent systems: protocols for agents, judges, tools and model providers, a `TaskResult` type, and adapters for Ollama, OpenAI and Anthropic, with no required dependencies.

The import name is `dynabots_core`. Python 3.10 or later.

## Install

```bash
pip install dynabots-core                # no dependencies
pip install "dynabots-core[ollama]"      # with the Ollama client
pip install "dynabots-core[openai]"      # with the OpenAI SDK
pip install "dynabots-core[anthropic]"   # with the Anthropic SDK
pip install "dynabots-core[all]"         # all three
```

## An agent

An agent is any class with a `name`, a list of `capabilities`, and `process_task` and
`health_check` methods. The protocol is checked by shape, not by inheritance.

```python
import asyncio

from dynabots_core import Agent, TaskResult


class WordCounter:
    name = "WordCounter"
    capabilities = ["count_words"]

    async def process_task(self, task_description, context):
        words = len(task_description.split())
        return TaskResult.success(task_id=context["task_id"], data={"words": words})

    async def health_check(self):
        return True


agent = WordCounter()
print(isinstance(agent, Agent))

result = asyncio.run(agent.process_task("count the words in this task", {"task_id": "t1"}))
print(result.outcome, result.data)
```

It prints:

```text
True
TaskOutcome.SUCCESS {'words': 6}
```

## A model provider

```python
import asyncio

from dynabots_core import LLMMessage
from dynabots_core.providers import OllamaProvider

llm = OllamaProvider(model="qwen2.5:7b")  # needs an Ollama server with the model pulled


async def main():
    reply = await llm.complete([
        LLMMessage(role="system", content="You are a helpful assistant."),
        LLMMessage(role="user", content="Hello!"),
    ])
    print(reply.content)


asyncio.run(main())
```

`OpenAIProvider(AsyncOpenAI(), model="gpt-4o")` and
`AnthropicProvider(AsyncAnthropic(), model="claude-opus-5-5")` take a client object you create.

## The protocols

| Protocol | What a class must provide |
|---|---|
| `Agent` | `name`, `capabilities`, `async process_task(task_description, context) -> TaskResult`, `async health_check() -> bool` |
| `Judge` | `async evaluate(task, submissions) -> Verdict`, where each `Submission` (in `dynabots_core.protocols.judge`) holds `agent`, `result`, `latency_ms`, `cost` |
| `LLMProvider` | `async complete(messages, temperature=0.1, max_tokens=2000, json_mode=False, tools=None) -> LLMResponse` |
| `Tool` | `name`, `description`, `parameters_schema` (JSON Schema), `async execute(**kwargs)` |

There are also storage protocols (`ExecutionStore`, `AuditStore`, `CacheStore`,
`ReputationStore`) and swarm protocols (`SwarmParticipant`, `SwarmMessageBus`).

## Orchestrators

ORC, where agents compete for each kind of task, is built on these protocols:
`pip install orc-arena` ([Lumi-node/ORC](https://github.com/Lumi-node/ORC)). Other orchestrators
named in older documentation have not been written.

## Links

- Documentation: https://lumi-node.github.io/Dynabots-core/
- Source: https://github.com/Lumi-node/Dynabots-core

## License

Apache License 2.0.
