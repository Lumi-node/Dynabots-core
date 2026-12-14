# Ideas

Other ways to coordinate agents that the `dynabots-core` protocols could support. None of these is written, scheduled or published: there is no package, no code and no date for any of them. ORC is the only orchestrator built on the protocols.

The names SAO, HIVE, FORGE and HEIST were working names for these ideas.

---

## What exists

| Package | Status |
|---------|--------|
| `dynabots-core` | Published on PyPI: the protocols, `TaskResult` and the model-provider adapters. |
| `orc-arena` | Published on PyPI: ORC, where agents compete for each domain. Source in [Lumi-node/ORC](https://github.com/Lumi-node/ORC). |

---

## Ideas that are not built

Each one would need only the protocols in `dynabots-core` (`Agent`, `Judge`, `TaskResult`, and for the swarm idea `SwarmParticipant` and `SwarmMessageBus`). What each would do is a sketch, not a design.

### SAO: levels of difficulty

Agents attempt a sequence of tasks of rising difficulty. An agent that fails an easy level does not move on to a harder one.

### HIVE: no leader

Agents with no central coordinator exchange messages over a bus and settle on an answer by voting. The `SwarmParticipant` and `SwarmMessageBus` protocols in `dynabots-core` are shaped for this; nothing implements them.

### FORGE: generator and critics

One agent proposes a solution, critic agents point out weaknesses, and the generator revises, for a fixed number of rounds.

### HEIST: tasks with dependencies

A set of tasks with dependencies between them. When a task fails, the plan is changed, for example by handing the task to a different agent. `TaskResult.should_continue` already tells a caller whether dependent work should go ahead.

---

## Writing your own orchestrator

Any of these can be written without touching `dynabots-core`: take agents that implement `Agent`, call `process_task`, and read the `TaskResult`. If you want to use `Judge` to compare results, see the [Judge protocol](../protocols/judge.md).

---

## Contributing

See [CONTRIBUTING.md](https://github.com/Lumi-node/Dynabots-core/blob/main/CONTRIBUTING.md). Areas where help is useful:

- Additional model-provider adapters
- Judges
- Storage backends for the storage protocols

---

## See Also

- [ORC](orc.md)
- [Agent protocol](../protocols/agent.md)
- [GitHub: Dynabots-core](https://github.com/Lumi-node/Dynabots-core)
