import os

from dotenv import load_dotenv
from langchain.chat_models import init_chat_model

load_dotenv()

PRIORITY_HEADERS = {
    "X-Vertex-AI-LLM-Request-Type": "shared",
    "X-Vertex-AI-LLM-Shared-Request-Type": "priority",
}


# Flash Lite for the photo and text checks (the user, 16 Dec 2026): on the learning flats their answers were no worse
# than a second 3.8 Flash run. The research agent, the AI appraiser and the description reader (listing_facts) stay on
# AI_MODEL: the reader on Flash Lite misread neighbourhoods and areas (new_044, new_118) and moved prices a lot.
LITE_MODEL = "google_genai:gemini-3.5-flash-lite"


def get_model(priority=False, timeout=None, name=None, tries=2, temperature=None, thinking=None):
    # name: which model, e.g. "google_genai:gemini-3.8-flash" (default: AI_MODEL from .env)
    # tries: how many times one call is sent before it counts as failed (2 = first try + 1 re-send)
    # timeout: seconds to wait for one answer (None = wait forever); after it the call is sent again
    # priority: Vertex AI priority traffic, used for the backup model (agent.py)
    # temperature: 0 for checks that must answer the same way every time (the building era)
    # thinking: "minimal", "low", "medium" or "high" (None = the model's own default)
    # With GOOGLE_API_KEY set the model is reached with that key; otherwise through Vertex AI
    # with your gcloud login (`gcloud auth application-default login`), the same way as tema-ops.
    name = name or os.environ["AI_MODEL"]
    more = {"temperature": temperature} if temperature is not None else {}
    if thinking:
        more["thinking_level"] = thinking
    if os.environ.get("GOOGLE_API_KEY"):
        return init_chat_model(name, max_retries=tries, timeout=timeout, **more)
    return init_chat_model(
        name,
        vertexai=True,
        project=os.environ["GOOGLE_CLOUD_PROJECT"],
        location=os.environ.get("GOOGLE_CLOUD_LOCATION", "global"),
        additional_headers=PRIORITY_HEADERS if priority else None,
        max_retries=tries,
        timeout=timeout,
        **more,
    )


if __name__ == "__main__":
    reply = get_model().invoke("Say hello in Georgian.")
    print(reply.text)
    print(reply.usage_metadata)
