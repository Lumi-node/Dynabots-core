# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [0.1.2] - 2026-12-14

### Changed

#### dynabots-core
- `AnthropicProvider` now defaults to `claude-opus-5-5`; the old default `claude-3-5-sonnet-20241022` has been retired by Anthropic.
- `AnthropicProvider` leaves `temperature` out of the request for models that reject it (the Claude 5 family, Opus 4.7 and 4.8). Before, the default temperature was always sent.
- Project URLs in the package metadata point at https://github.com/Lumi-node/Dynabots-core and the documentation site.
- `dynabots_core.__version__` now matches the package version (it read 0.1.0 in 0.1.1).
- The PyPI description (`packages/core/README.md`) is rewritten: it named packages that do not exist and the wrong licence.

#### dynabots-orc (not published)
- Lint fixes (import order, two long lines); the lint rule set is pinned in `pyproject.toml`.

#### Documentation
- The roadmap page is now "Ideas": orchestrators that are not built, with no dates and no code.
- The ORC page uses `orc-arena` and the API that exists.
- Corrected the provider, protocol and storage pages where they described behaviour the code does not have, and removed prices and model comparisons that had no source.

## [0.1.0] - 2026-03-23

### Added

#### dynabots-core
- Agent, LLMProvider, Judge, Tool protocols with `@runtime_checkable` support
- Storage protocols: ExecutionStore, AuditStore, CacheStore, ReputationStore
- Swarm protocols: SwarmParticipant, SwarmMessageBus
- LLM providers: OpenAI, Anthropic, Ollama with unified interface
- TaskResult value object with factory methods and serialization
- Verdict and Submission dataclasses for judge evaluations
- Tool format converters for OpenAI and Anthropic schemas
- PEP 561 py.typed marker for type checker support

#### dynabots-orc
- Arena orchestration with warlord/challenger/trial system
- ArenaConfig for challenge probability, cooldowns, rotation limits
- Trial execution with parallel and sequential modes
- LLMJudge for LLM-based evaluation of agent submissions
- MetricsJudge for accuracy/latency/cost scoring
- ConsensusJudge for multi-judge voting
- Challenge strategies: AlwaysChallenge, ReputationBased, CooldownStrategy, SpecialistStrategy
- Reputation tracking with domain-scoped scores
- Hook system for challenge, succession, and trial events
- Dynamic agent registration and unregistration
