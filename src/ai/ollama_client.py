
import json
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen


OLLAMA_URL = "http://localhost:11434/api/chat"
DEFAULT_MODEL = "qwen3:4b-instruct"


class OllamaError(Exception):
    """Raised when communication with the local Ollama service fails."""


def generate_response(
    messages,
    model=DEFAULT_MODEL,
    timeout=120,
    temperature=0.2,
    max_tokens=400,
):
    """
    Generate a response using a locally running Ollama model.

    Parameters
    ----------
    messages : list
        Chat messages containing role and content.
    model : str
        Name of the locally installed Ollama model.
    timeout : int
        Maximum time to wait for the model response.
    temperature : float
        Controls response randomness.
    max_tokens : int
        Maximum number of generated tokens.

    Returns
    -------
    str
        The model's final response text.

    Raises
    ------
    OllamaError
        If Ollama is unavailable, times out or returns an invalid response.
    """

    payload = {
        "model": model,
        "messages": messages,
        "stream": False,
        "options": {
            "temperature": temperature,
            "num_predict": max_tokens,
        },
    }

    request = Request(
        OLLAMA_URL,
        data=json.dumps(payload).encode("utf-8"),
        headers={"Content-Type": "application/json"},
        method="POST",
    )

    try:
        with urlopen(request, timeout=timeout) as response:
            response_data = json.loads(
                response.read().decode("utf-8")
            )

    except HTTPError as exc:
        raise OllamaError(
            f"Ollama returned HTTP error {exc.code}."
        ) from exc

    except (URLError, TimeoutError, OSError) as exc:
        raise OllamaError(
            "Could not connect to Ollama. Make sure the Ollama "
            "application is running on this computer."
        ) from exc

    except (json.JSONDecodeError, UnicodeDecodeError) as exc:
        raise OllamaError(
            "Ollama returned an invalid response."
        ) from exc

    message = response_data.get("message", {})
    content = message.get("content", "")

    if not isinstance(content, str) or not content.strip():
        raise OllamaError(
            "The model returned an empty response."
        )

    return content.strip()
