# dynabots-core

dynabots-core is a small Python package of shared interfaces for AI agent systems: protocols
for agents, judges, tools and model providers, a `TaskResult` type, and adapters for Ollama,
OpenAI and Anthropic, with no required dependencies.

<p align="center">
  <a href="https://pypi.org/project/dynabots-core/"><img src="https://img.shields.io/pypi/v/dynabots-core" alt="PyPI version"></a>
  <a href="https://github.com/Lumi-node/Dynabots-core/actions/workflows/ci.yml"><img src="https://img.shields.io/github/actions/workflow/status/Lumi-node/Dynabots-core/ci.yml?branch=main&label=CI" alt="CI status"></a>
  <a href="LICENSE"><img src="https://img.shields.io/github/license/Lumi-node/Dynabots-core" alt="License"></a>
  <a href="https://pypi.org/project/dynabots-core/"><img src="https://img.shields.io/pypi/pyversions/dynabots-core" alt="Python versions"></a>
</p>

| You want | Install | Source |
|---|---|---|
| The shared interfaces, to write agents, judges, tools or model providers | `pip install dynabots-core` | this repository, [`packages/core`](packages/core/) |
| ORC: agents that compete to handle each kind of task | `pip install orc-arena` (brings dynabots-core with it) | [Lumi-node/ORC](https://github.com/Lumi-node/ORC) |

This repository also holds [`packages/orc`](packages/orc/), an earlier copy of the ORC engine
named `dynabots-orc`. It is not on PyPI. It is the engine as it was in ORC's first commit:
it lacks ORC's themed API and the later fix that keeps the leader on a tie. For ORC, install
`orc-arena`.

**Status:** ORC is the only published orchestrator built on these protocols. The documentation's
"Ideas" page lists other orchestrators as not built and not scheduled.

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="docs/assets/figures/layers-dark.svg">
    <img src="docs/assets/figures/layers-light.svg" alt="Your application sends a task to an orchestrator. The published one is ORC's Arena, from the orc-arena package; other orchestrators are planned and not built. The orchestrator works only through the dynabots-core protocols: it calls an agent's process_task and a judge's evaluate. An agent returns a TaskResult and can use an LLMProvider and tools. The Ollama, OpenAI and Anthropic providers implement LLMProvider." width="760">
  </picture>
</p>

Agent systems need the same few pieces again and again: a way to hand an agent a task, a
result the caller can act on, a way to compare two results, and a way to call a model.
dynabots-core defines each as a Python protocol. A protocol is checked by shape: any class
with the right attributes and methods qualifies, without inheriting from anything. Code
written against the protocols, such as ORC's Arena, then works with any agent, judge or model
provider that has that shape. The package is interfaces and adapters only; there are no
measurements here.

## Try it

```bash
pip install dynabots-core
```

Python 3.10 or later. An agent is any class with a `name`, a list of `capabilities`, and
`process_task` and `health_check` methods:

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
print(isinstance(agent, Agent))  # the protocol is checked by shape, not by inheritance

result = asyncio.run(agent.process_task("count the words in this task", {"task_id": "t1"}))
print(result.outcome, result.data)
```

It prints:

```text
True
TaskOutcome.SUCCESS {'words': 6}
```

`isinstance` checks only that the attributes exist, not their signatures. The same object can
be handed to an orchestrator. With ORC installed (`pip install orc-arena`):

```python
from orc import Arena, MetricsJudge

arena = Arena(agents=[WordCounter()], judge=MetricsJudge())
result = asyncio.run(arena.process("count the words in this task", domain="count_words"))
print(result.winner, result.data)  # WordCounter {'words': 6}
```

ORC uses an agent's `domains` to decide which agents compete for a task, and falls back to its
`capabilities`, as here. The [ORC README](https://github.com/Lumi-node/ORC#readme) shows two
agents competing.

## How it works

### The protocols

| Protocol | What a class must provide | Who calls it |
|---|---|---|
| `Agent` | `name`, `capabilities`, `async process_task(task_description, context) -> TaskResult`, `async health_check() -> bool`; optionally `domains` | An orchestrator, such as ORC's Arena |
| `Judge` | `async evaluate(task, submissions) -> Verdict`. Each `Submission` holds `agent`, `result`, `latency_ms`, `cost` | An orchestrator comparing two attempts; ORC ships `MetricsJudge`, `LLMJudge`, `ConsensusJudge` |
| `LLMProvider` | `async complete(messages, temperature=0.1, max_tokens=2000, json_mode=False, tools=None) -> LLMResponse` | Agents and judges that call a model |
| `Tool` | `name`, `description`, `parameters_schema` (JSON Schema), `async execute(**kwargs)` | Agents; `tool_to_openai_format` and `tool_to_anthropic_format` convert a tool for those APIs |

A `Verdict` has `winner` (an agent name, or `"tie"`), `reasoning`, `scores`, `confidence` and
`metadata`. `LLMMessage` and `LLMResponse` are the message and reply types of `LLMProvider`.

The package also defines protocols that nothing in these repositories implements yet:
storage (`ExecutionStore`, `AuditStore`, `CacheStore`, `ReputationStore`), swarm
(`SwarmParticipant`, `SwarmMessageBus`) and deployment runtimes (`DeploymentRuntime` and
related types, in `dynabots_core.protocols`). ORC's Arena accepts a `ReputationStore`.

### TaskResult

`TaskResult` is an immutable record of one task's outcome. It tells the caller whether work
that depends on the task should go ahead (`should_continue`).

```python
from dynabots_core import TaskResult

result = TaskResult.success(task_id="t1", data={"count": 42})
result = TaskResult.no_action_needed(task_id="t1", reason="Already up to date")
result = TaskResult.failure(task_id="t1", error="Connection failed")
```

| Constructor | `outcome` | `should_continue` |
|---|---|---|
| `TaskResult.success(task_id, data)` | `SUCCESS` | `True` |
| `TaskResult.partial(task_id, data, reason)` | `PARTIAL` | `True` |
| `TaskResult.no_action_needed(task_id, reason)` | `NO_ACTION_NEEDED` | `False` |
| `TaskResult.skipped(task_id, reason)` | `SKIPPED` | `False` |
| `TaskResult.failure(task_id, error)` | `FAILURE` | `False` |

Each also takes `metadata`, and all but `skipped` take `duration_ms`. Properties
`is_success`, `is_failure`, `is_skipped`, `is_no_action_needed` and `is_actionable` read the
outcome; `to_dict()` and `from_dict()` convert it.

### Model providers

Each provider implements `LLMProvider` for one service. The OpenAI and Anthropic providers take
a client object you create; the Ollama provider creates its own.

```python
import asyncio

from anthropic import AsyncAnthropic
from openai import AsyncOpenAI

from dynabots_core import LLMMessage
from dynabots_core.providers import AnthropicProvider, OllamaProvider, OpenAIProvider

local = OllamaProvider(model="qwen2.5:7b")  # any model pulled with `ollama pull`
openai = OpenAIProvider(AsyncOpenAI(), model="gpt-4o")
claude = AnthropicProvider(AsyncAnthropic(), model="claude-opus-5-5")


async def main():
    reply = await local.complete([
        LLMMessage(role="system", content="You are a helpful assistant."),
        LLMMessage(role="user", content="What is 2 + 2?"),
    ])
    print(reply.content)


asyncio.run(main())
```

| Provider | Arguments | Default `model` in the code | Needs |
|---|---|---|---|
| `OllamaProvider` | `model`, `host=None`, `options=None` | `qwen2.5:72b` | `pip install "dynabots-core[ollama]"` and an Ollama server (default `http://localhost:11434`) |
| `OpenAIProvider` | `client`, `model` | `gpt-4o` | An `AsyncOpenAI` or `AsyncAzureOpenAI` client; `pip install "dynabots-core[openai]"` |
| `AnthropicProvider` | `client`, `model`, `max_tokens=4096` | `claude-opus-5-5`. The provider leaves `temperature` out of the request for the Claude 5 family and Opus 4.7 and 4.8, which reject it | An `AsyncAnthropic` client; `pip install "dynabots-core[anthropic]"` |

`OllamaProvider` also has `list_models()` and `pull_model(model)`.

## Reference

### Install

```bash
pip install dynabots-core                # no dependencies
pip install "dynabots-core[ollama]"      # with the Ollama client
pip install "dynabots-core[openai]"      # with the OpenAI SDK
pip install "dynabots-core[anthropic]"   # with the Anthropic SDK
pip install "dynabots-core[all]"         # all three
```

The import name is `dynabots_core`.

### Examples

The scripts in [`packages/examples`](packages/examples/) use a local Ollama server where they
can.

| File | What it shows |
|---|---|
| [`simple_agent_example.py`](packages/examples/simple_agent_example.py) | An agent that answers questions about a small in-memory employee list. It asks an Ollama model when the `ollama` package is installed, and matches keywords otherwise. |
| [`core_providers_example.py`](packages/examples/core_providers_example.py) | One prompt through Ollama, then OpenAI and Anthropic when their API keys are set, then Ollama's JSON mode. Its Anthropic model ID is `claude-haiku-5-5`. |
| [`orc_arena_example.py`](packages/examples/orc_arena_example.py) | Three agents in the `dynabots_orc` Arena, judged by an `LLMJudge` on Ollama, or by a stand-in judge that prefers the faster agent when the `ollama` package is missing. Needs `packages/orc` installed from source. |

### Development

```bash
git clone https://github.com/Lumi-node/Dynabots-core.git
cd Dynabots-core

pip install -e "packages/core[dev]"
pip install -e "packages/orc[dev]"

pytest packages/core/tests/ packages/orc/tests/ -v
```

### Repository layout

```text
packages/
  core/                dynabots-core, the package on PyPI
    dynabots_core/
      protocols/       Agent, Judge, LLMProvider, Tool; storage, swarm, runtime
      providers/       OllamaProvider, OpenAIProvider, AnthropicProvider
      value_objects/   TaskResult
      tools/           tool format helpers
    tests/
  orc/                 dynabots-orc, an earlier copy of the ORC engine; not on PyPI
  examples/            runnable examples
docs/                  documentation site source; figure sources in docs/assets/figures/src
```

## Contributing

See [CONTRIBUTING.md](CONTRIBUTING.md).

## License

Apache License 2.0. See [LICENSE](LICENSE) and [NOTICE](NOTICE).
