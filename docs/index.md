---
hide:
  - navigation
  - toc
---

<style>
  .md-typeset h1 { display: none; }
</style>

<div class="hero" markdown>

# **DynaBots**

### Shared interfaces for AI agent systems in Python.

Protocols for agents, judges, tools and model providers, a `TaskResult` type, and adapters
for Ollama, OpenAI and Anthropic. No required dependencies.

[Get Started](getting-started/installation.md){ .md-button .md-button--primary }
[View on GitHub](https://github.com/Lumi-node/Dynabots-core){ .md-button }

</div>

---

<div class="grid cards" markdown>

-   :material-protocol:{ .lg .middle } **Protocols, not base classes**

    ---

    Implement the right methods and your class qualifies, by Python's structural typing.

    [:octicons-arrow-right-24: Learn the protocols](getting-started/concepts.md)

-   :material-swap-horizontal:{ .lg .middle } **Any LLM**

    ---

    One `complete()` interface over Ollama, OpenAI and Anthropic, so code written against
    it does not change when the provider does.

    [:octicons-arrow-right-24: Provider guide](providers/overview.md)

-   :material-sword-cross:{ .lg .middle } **ORC: competing agents**

    ---

    In ORC's Arena, agents compete for each domain. A judge compares them and the winner
    leads until challenged.

    [:octicons-arrow-right-24: Explore ORC](ecosystem/orc.md)

-   :material-puzzle:{ .lg .middle } **Orchestrators on top**

    ---

    `dynabots-core` defines the interfaces. ORC is the one orchestrator built on them;
    other ideas are listed as not built.

    [:octicons-arrow-right-24: Ideas, not built](ecosystem/roadmap.md)

</div>

---

## Quick Example

=== "Define an Agent"

    ```python
    from dynabots_core import Agent, TaskResult

    class DataAgent:
        @property
        def name(self) -> str:
            return "DataAgent"

        @property
        def capabilities(self) -> list[str]:
            return ["fetch_data", "analyze"]

        @property
        def domains(self) -> list[str]:
            return ["data", "analytics"]

        async def process_task(self, task: str, context: dict) -> TaskResult:
            result = await self.do_work(task)
            return TaskResult.success(task_id=context["task_id"], data=result)
    ```

=== "Use Any LLM"

    ```python
    from dynabots_core.providers import OllamaProvider, OpenAIProvider, AnthropicProvider

    # Local (free)
    llm = OllamaProvider(model="qwen2.5:7b")

    # OpenAI
    from openai import AsyncOpenAI
    llm = OpenAIProvider(AsyncOpenAI(), model="gpt-4o")

    # Anthropic
    from anthropic import AsyncAnthropic
    llm = AnthropicProvider(AsyncAnthropic(), model="claude-opus-5-5")
    ```

=== "Run an Arena (ORC)"

    ```python
    # pip install orc-arena
    from orc import Arena, MetricsJudge

    arena = Arena(
        agents=[DataAgent(), AnalyticsAgent()],
        judge=MetricsJudge(),
        on_succession=lambda old, new, domain: print(f"{new} replaces {old} in {domain}"),
    )

    result = await arena.process("Analyze Q4 sales data", domain="analytics")
    print(f"Winner: {result.winner}")
    ```

---

## Architecture

```
┌─────────────────────────────────────────────┐
│              Your Application               │
└─────────────────────────────────────────────┘
                      │
                      ▼
           ┌─────────────────────┐
           │  ORC (orc-arena)    │   other orchestrators: not built
           └──────────┬──────────┘
                      ▼
           ┌─────────────────────┐
           │   dynabots-core     │
           │  Protocols & Types  │
           └──────────┬──────────┘
                      │
        ┌─────────────┼─────────────┐
        ▼             ▼             ▼
   ┌─────────┐  ┌──────────┐  ┌──────────┐
   │ Ollama  │  │  OpenAI  │  │Anthropic │
   └─────────┘  └──────────┘  └──────────┘
```

---

## Packages

| Package | Install | Description |
|---------|---------|-------------|
| **dynabots-core** | `pip install dynabots-core` | Protocols, model providers, `TaskResult` |
| **orc-arena** | `pip install orc-arena` | ORC: agents compete for each domain |

Other orchestration ideas are on the [Ideas](ecosystem/roadmap.md) page. None is built.

---

<div class="grid cards" markdown>

-   :material-book-open-variant:{ .lg .middle } **Documentation**

    ---

    [:octicons-arrow-right-24: Getting Started](getting-started/installation.md)
    [:octicons-arrow-right-24: Protocol Reference](protocols/agent.md)
    [:octicons-arrow-right-24: Provider Guide](providers/overview.md)
    [:octicons-arrow-right-24: TaskResult Semantics](value-objects/task-result.md)

-   :material-github:{ .lg .middle } **Community**

    ---

    [:octicons-arrow-right-24: GitHub](https://github.com/Lumi-node/Dynabots-core)
    [:octicons-arrow-right-24: PyPI — dynabots-core](https://pypi.org/project/dynabots-core/)
    [:octicons-arrow-right-24: PyPI — orc-arena](https://pypi.org/project/orc-arena/)
    [:octicons-arrow-right-24: ORC Docs](https://lumi-node.github.io/ORC/)

</div>
