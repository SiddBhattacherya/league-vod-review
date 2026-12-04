"""Call whichever LLM .env picks, so the coach isn't tied to one provider.

LLM_PROVIDER=anthropic  (default) Anthropic API, key in ANTHROPIC_API_KEY
LLM_PROVIDER=openai     any OpenAI-compatible API: OpenAI, DeepSeek, Groq, OpenRouter, Gemini, local Ollama, ...
                        key in LLM_API_KEY; LLM_BASE_URL for anything that isn't OpenAI itself
LLM_MODEL               the model name at that provider (optional for anthropic)
"""
import os

from dotenv import load_dotenv

DEFAULT_ANTHROPIC_MODEL = "claude-opus-5-5"
TIMEOUT_S = 180  # give up on a request after 3 minutes instead of waiting forever (free models can be slow)
TIMED_OUT = "the model didn't answer within 3 minutes: try again later, or pick a faster model in .env"


def complete(system, user):
    load_dotenv()
    provider = os.environ.get("LLM_PROVIDER", "anthropic")
    model = os.environ.get("LLM_MODEL")
    if provider == "anthropic":
        return _anthropic(system, user, model or DEFAULT_ANTHROPIC_MODEL)
    if provider == "openai":
        if not model:
            raise RuntimeError("set LLM_MODEL in .env for the openai provider")
        return _openai(system, user, model)
    raise RuntimeError(f"unknown LLM_PROVIDER {provider!r}: use 'anthropic' or 'openai'")


def _anthropic(system, user, model):
    import anthropic
    try:
        response = anthropic.Anthropic(timeout=TIMEOUT_S, max_retries=0).messages.create(
            model=model, max_tokens=16000, system=system,
            messages=[{"role": "user", "content": user}])
    except anthropic.APITimeoutError:
        raise RuntimeError(TIMED_OUT) from None
    if response.stop_reason == "refusal":
        raise RuntimeError("the model declined to answer")
    return "".join(b.text for b in response.content if b.type == "text")


def _openai(system, user, model):
    from openai import APITimeoutError, OpenAI
    # max_retries=0: the SDK would otherwise retry a timed-out request twice, tripling the wait
    client = OpenAI(api_key=os.environ.get("LLM_API_KEY"), base_url=os.environ.get("LLM_BASE_URL"),
                    timeout=TIMEOUT_S, max_retries=0)
    try:
        response = client.chat.completions.create(
            model=model, messages=[{"role": "system", "content": system}, {"role": "user", "content": user}])
    except APITimeoutError:
        raise RuntimeError(TIMED_OUT) from None
    return response.choices[0].message.content
