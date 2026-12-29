import json
from functools import lru_cache
from typing import Any, Literal

from app.schemas.chat import TripExtraction


Provider = Literal["openai", "gemini", "groq", "anthropic"]


class LLMProviderError(RuntimeError):
    def __init__(self, provider: str, cause: Exception) -> None:
        self.provider = provider
        self.cause_type = type(cause).__name__
        super().__init__(f"{provider} request failed ({self.cause_type}).")


@lru_cache(maxsize=4)
def _get_client(provider: Provider, api_key: str) -> Any:
    if provider == "openai":
        from openai import AsyncOpenAI

        return AsyncOpenAI(api_key=api_key)

    if provider == "gemini":
        from google import genai

        return genai.Client(api_key=api_key)

    if provider == "groq":
        from groq import AsyncGroq

        return AsyncGroq(api_key=api_key)

    from anthropic import AsyncAnthropic

    return AsyncAnthropic(api_key=api_key)


async def extract_with_provider(
    provider: Provider,
    api_key: str,
    model: str,
    system_prompt: str,
    message: str,
) -> TripExtraction:
    try:
        if provider == "openai":
            return await _extract_openai(
                api_key,
                model,
                system_prompt,
                message,
            )
        if provider == "gemini":
            return await _extract_gemini(
                api_key,
                model,
                system_prompt,
                message,
            )
        if provider == "groq":
            return await _extract_groq(
                api_key,
                model,
                system_prompt,
                message,
            )
        return await _extract_anthropic(
            api_key,
            model,
            system_prompt,
            message,
        )
    except LLMProviderError:
        raise
    except Exception as error:
        raise LLMProviderError(provider, error) from error


async def _extract_openai(
    api_key: str,
    model: str,
    system_prompt: str,
    message: str,
) -> TripExtraction:
    client = _get_client("openai", api_key)
    response = await client.responses.parse(
        model=model,
        input=[
            {"role": "developer", "content": system_prompt},
            {"role": "user", "content": message},
        ],
        text_format=TripExtraction,
    )
    if response.output_parsed is None:
        raise ValueError("The model returned no structured trip data.")
    return _validate_extraction(response.output_parsed)


async def _extract_gemini(
    api_key: str,
    model: str,
    system_prompt: str,
    message: str,
) -> TripExtraction:
    from google.genai import types

    client = _get_client("gemini", api_key)
    response = await client.aio.models.generate_content(
        model=model,
        contents=message,
        config=types.GenerateContentConfig(
            system_instruction=system_prompt,
            response_mime_type="application/json",
            response_schema=TripExtraction,
        ),
    )
    parsed = getattr(response, "parsed", None)
    if parsed is not None:
        return _validate_extraction(parsed)
    if not response.text:
        raise ValueError("The model returned no structured trip data.")
    return _validate_extraction(json.loads(response.text))


async def _extract_groq(
    api_key: str,
    model: str,
    system_prompt: str,
    message: str,
) -> TripExtraction:
    client = _get_client("groq", api_key)
    response = await client.chat.completions.create(
        model=model,
        messages=[
            {
                "role": "system",
                "content": (
                    f"{system_prompt} Return only a valid JSON object matching "
                    f"this schema: {json.dumps(TripExtraction.model_json_schema())}"
                ),
            },
            {"role": "user", "content": message},
        ],
        response_format={"type": "json_object"},
    )
    content = response.choices[0].message.content
    if not content:
        raise ValueError("The model returned no structured trip data.")
    return _validate_extraction(json.loads(content))


async def _extract_anthropic(
    api_key: str,
    model: str,
    system_prompt: str,
    message: str,
) -> TripExtraction:
    client = _get_client("anthropic", api_key)
    response = await client.messages.create(
        model=model,
        max_tokens=1024,
        system=system_prompt,
        messages=[{"role": "user", "content": message}],
        tools=[
            {
                "name": "extract_trip_updates",
                "description": "Return the extracted trip request fields.",
                "input_schema": TripExtraction.model_json_schema(),
            }
        ],
        tool_choice={"type": "tool", "name": "extract_trip_updates"},
    )
    for block in response.content:
        if block.type == "tool_use" and block.name == "extract_trip_updates":
            return _validate_extraction(block.input)
    raise ValueError("The model did not call the trip extraction tool.")


def _validate_extraction(value: Any) -> TripExtraction:
    if isinstance(value, TripExtraction):
        return value
    return TripExtraction.model_validate(value)