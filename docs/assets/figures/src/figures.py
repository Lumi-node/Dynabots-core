#!/usr/bin/env python3
"""README figures for dynabots-core. Run: python3 figures.py  (writes into the folder above)."""

import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from figkit import Fig  # noqa: E402

OUT = HERE.parent


def layers() -> Fig:
    """What is published: an orchestrator on top, the protocols in this package, the providers."""
    f = Fig(
        760, 392,
        "Your application sends a task to an orchestrator. The published one is ORC's "
        "Arena, from the orc-arena package; other orchestrators are planned and not built. "
        "The orchestrator works only through the dynabots-core protocols: it calls an "
        "agent's process_task and a judge's evaluate. An agent returns a TaskResult and can "
        "use an LLMProvider and tools. The Ollama, OpenAI and Anthropic providers implement "
        "LLMProvider.",
    )
    f.tag(24, 22, "How the pieces fit")

    f.box(24, 40, 136, 56, "Your application", id="app")
    f.box(214, 40, 196, 56, "ORC Arena", "orc-arena, separate repository", id="orc")
    f.box(450, 40, 196, 56, "Other orchestrators", "planned, not built", kind="ghost", id="later")
    f.link("app", "orc", "a task")

    f.group(24, 132, 712, 138, id="core")
    f.tag(36, 151, "dynabots-core: protocols")
    xs = [36, 178, 320, 462, 604]
    w, y, h = 120, 172, 80
    f.box(xs[0], y, w, h, "TaskResult", "the outcome an\nagent returns", id="result")
    f.box(xs[1], y, w, h, "Agent", "process_task()\nyou write it", kind="accent", id="agent")
    f.box(xs[2], y, w, h, "Judge", "evaluate()\npicks a winner", id="judge")
    f.box(xs[3], y, w, h, "LLMProvider", "complete()\ncalls a model", id="llm")
    f.box(xs[4], y, w, h, "Tool", "execute()\nruns a function", id="tool")
    f.arrow((238, 96), (238, 172), _ends=("orc", "agent"))
    f.arrow((380, 96), (380, 172), _ends=("orc", "judge"))
    f.text(250, 120, "calls", "note")
    f.text(392, 120, "calls", "note")

    f.box(462, 306, 262, 56, "Providers", "Ollama, OpenAI, Anthropic", id="prov")
    f.arrow((522, 306), (522, 252), _ends=("prov", "llm"))
    f.text(530, 290, "implement", "note")

    f.text(24, 334, "You write the agents.", "say")
    f.text(24, 352, "The orchestrator needs only the protocols.", "say")
    f.text(24, 378, "No required dependencies; a provider needs its vendor's SDK.", "note")
    return f


if __name__ == "__main__":
    print(layers().save(OUT / "layers"))
