"""
llm_client — thin Claude client for the adas process (meta-agent + the parent side of the sandbox LLM-RPC).
Standalone (anthropic SDK + env ANTHROPIC_API_KEY) — does NOT import pixelle_video. Only the PARENT holds the key;
the sandboxed candidate reaches the LLM only via RPC, so the child never sees a key.
"""
from __future__ import annotations

from typing import Callable, Optional


def make_claude(model: str = "claude-sonnet-4-6", max_tokens: int = 3000,
                api_key: Optional[str] = None, system: str = "",
                on_usage: Optional[Callable[[int, int, str], None]] = None) -> Callable[[str], str]:
    """Returns complete(prompt)->str backed by the Anthropic Claude API. Raises at call time if SDK/key missing
    (sandbox + search handle that by degrading / logging). If on_usage is given it is called with
    (input_tokens, output_tokens, model) after each call for cost/budget accounting."""
    import anthropic
    client = anthropic.Anthropic(api_key=api_key)   # api_key=None → SDK reads ANTHROPIC_API_KEY

    def complete(prompt: str) -> str:
        kwargs = {"model": model, "max_tokens": max_tokens,
                  "messages": [{"role": "user", "content": prompt}]}
        if system:
            kwargs["system"] = system
        msg = client.messages.create(**kwargs)
        if on_usage is not None:
            try:
                on_usage(int(msg.usage.input_tokens), int(msg.usage.output_tokens), model)
            except Exception:
                pass
        return "".join(b.text for b in msg.content if getattr(b, "type", "") == "text")

    return complete
