# ORC: agents that compete

ORC is an orchestrator built on the `dynabots-core` protocols. Agents that claim the same domain compete for tasks in it. A judge compares their results, the winner leads that domain, and a later challenger can replace it.

ORC is a separate project: [Lumi-node/ORC](https://github.com/Lumi-node/ORC), published as `orc-arena`. This page covers how it uses the `dynabots-core` protocols. The ORC README and documentation are the reference for ORC itself.

ORC's own words, with the plain meaning:

| ORC term | Meaning |
|----------|---------|
| Arena | The object that routes tasks and runs trials |
| Warlord | The agent currently leading a domain |
| Challenger | An agent that claims the same domain and may be sent against the Warlord |
| Trial | One task given to both, with a `Judge` choosing the better result |
| Succession | The challenger wins and becomes the Warlord |

---

## Installation

```bash
pip install orc-arena
```

The import name is `orc`. It installs `dynabots-core` as a dependency. This repository also
holds an earlier copy of the engine under `packages/orc`, named `dynabots-orc`. It is not on
PyPI, and the code on this page uses `orc`.

---

## Quick example

Two agents share the `analytics` domain. `MetricsJudge` compares their results by latency,
cost and an optional accuracy check, so no model is needed.

```python
import asyncio

from dynabots_core import TaskResult
from orc import Arena, MetricsJudge


class DataAgent:
    name = "DataAgent"
    capabilities = ["fetch_data", "query"]
    domains = ["data", "analytics"]

    async def process_task(self, task, context):
        return TaskResult.success(task_id=context["task_id"], data={"records": 42})

    async def health_check(self):
        return True


class AnalyticsAgent:
    name = "AnalyticsAgent"
    capabilities = ["analyze", "visualize"]
    domains = ["analytics", "reporting"]

    async def process_task(self, task, context):
        return TaskResult.success(
            task_id=context["task_id"], data={"insights": ["trend_up", "anomaly_detected"]}
        )

    async def health_check(self):
        return True


async def main():
    arena = Arena(
        agents=[DataAgent(), AnalyticsAgent()],
        judge=MetricsJudge(),
        on_challenge=lambda warlord, challenger, domain: print(
            f"Challenge in {domain}: {challenger} vs {warlord}"
        ),
        on_succession=lambda old, new, domain: print(f"{new} replaces {old} in {domain}"),
    )

    result = await arena.process("Analyze Q4 sales data", domain="analytics")
    print("Winner:", result.winner)
    print("Challenged:", result.was_challenged)


asyncio.run(main())
```

Whether a challenge happens is random (see `challenge_probability` below), so a run may print
no challenge line and `Challenged: False`. The agent that claimed `analytics` first
(`DataAgent`) is the Warlord until a trial says otherwise.

---

## How the Arena uses the protocols

- It calls each agent's `process_task(task, context)` and reads the `TaskResult`.
- It collects the results as `Submission` objects and calls the judge's `evaluate(task, submissions)`, which returns a `Verdict`.
- It treats an agent's `domains` as the domains the agent claims, and falls back to `capabilities` when there is no `domains`.
- It can write reputation changes to a `ReputationStore`.

---

## The Arena

```python
from orc import Arena, ArenaConfig

arena = Arena(
    agents=[agent1, agent2, agent3],
    judge=judge,
    config=ArenaConfig(challenge_probability=0.3),
    reputation_store=None,        # optional ReputationStore
    on_challenge=None,            # (warlord, challenger, domain)
    on_succession=None,           # (old_warlord, new_warlord, domain)
    on_trial_complete=None,       # (verdict)
)

result = await arena.process("task description", domain="analytics")
```

`process` returns a `TrialResult`: `winner`, `winner_result` (a `TaskResult`), `data`,
`was_challenged`, `verdict`, `warlord_result`, `challenger_result`, `trial_id`, `timestamp`
and `duration_ms`. Without a `domain`, the Arena guesses one from the task text.

Reading state:

```python
arena.get_warlord("analytics")                 # name of the current leader, or None
arena.get_reputation("DataAgent", "data")      # float, starts at 0.5
arena.get_leaderboard("analytics", limit=10)   # list of dicts: agent, reputation, wins, losses, is_warlord
arena.get_trial_history(limit=50)              # list of TrialResult
arena.register_agent(agent)
arena.unregister_agent("DataAgent")
```

`ArenaConfig` fields: `challenge_probability`, `min_reputation_to_challenge`,
`challenge_cooldown_seconds`, `min_trials_for_leadership`, `leadership_decay_rate`,
`max_consecutive_defenses`, `trial_timeout_seconds`, `parallel_trial_execution` and
`default_reputation`. The defaults are in the ORC source. In orc-arena 0.1.0 and the copy in this repository,
the Arena does not read `min_trials_for_leadership` or `leadership_decay_rate`.

---

## Judges

ORC ships three judges. Any object with `async evaluate(task, submissions) -> Verdict`
works, including one you write against the [Judge protocol](../protocols/judge.md).

```python
from orc import ConsensusJudge, LLMJudge, MetricsJudge
from dynabots_core.providers import OllamaProvider

llm_judge = LLMJudge(OllamaProvider(model="qwen2.5:7b"))   # asks a model to compare
metrics_judge = MetricsJudge()                             # latency, cost, optional accuracy check
consensus = ConsensusJudge([llm_judge, metrics_judge])     # majority vote
```

`LLMJudge` needs a running model server. `MetricsJudge(weights=None, accuracy_checker=None,
latency_threshold_ms=5000, cost_threshold=0.10)` and `ConsensusJudge(judges,
require_majority=True, tiebreaker="first")` have the arguments shown.

---

## Challenge strategies

An agent can carry a `challenge_strategy` attribute that decides whether it challenges. The
default is `AlwaysChallenge`, which still depends on `challenge_probability`.

```python
from orc import CooldownStrategy, ReputationBased, SpecialistStrategy


class WebSearchAgent:
    name = "WebSearchAgent"
    capabilities = ["search_web"]
    domains = ["search"]
    challenge_strategy = ReputationBased(threshold=0.1)
    # ... process_task and health_check as above


# Other strategies:
CooldownStrategy(base_cooldown=300, loss_multiplier=2.0, max_cooldown=3600)
SpecialistStrategy(specialties=["search"], min_reputation=0.3)
```

---

## Storage

The Arena takes a `ReputationStore` and writes score changes to it. It has no parameters
for the other storage protocols. See [Storage](../protocols/storage.md).

---

## See also

- [ORC repository](https://github.com/Lumi-node/ORC)
- [Agent protocol](../protocols/agent.md)
- [Judge protocol](../protocols/judge.md)
- [Ideas, not built](roadmap.md)
