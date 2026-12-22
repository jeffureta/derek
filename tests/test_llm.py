import json
import httpx
from derek.llm import OpenRouterClient, OllamaClient


def test_openrouter_client_sends_expected_payload():
    captured = {}

    def handler(request: httpx.Request) -> httpx.Response:
        captured["url"] = str(request.url)
        captured["auth"] = request.headers.get("Authorization")
        captured["body"] = json.loads(request.content.decode("utf-8"))
        return httpx.Response(
            200,
            json={"choices": [{"message": {"content": "hello from openrouter"}}]},
        )

    transport = httpx.MockTransport(handler)
    with httpx.Client(transport=transport) as http:
        client = OpenRouterClient(api_key="test-key", model="openrouter/free", http_client=http)
        out = client.complete(system="sys", user="usr")

    assert out == "hello from openrouter"
    assert captured["url"].endswith("/chat/completions")
    assert captured["auth"] == "Bearer test-key"
    assert captured["body"]["model"] == "openrouter/free"


def test_ollama_client_sends_expected_payload():
    captured = {}

    def handler(request: httpx.Request) -> httpx.Response:
        captured["url"] = str(request.url)
        captured["body"] = json.loads(request.content.decode("utf-8"))
        return httpx.Response(200, json={"message": {"content": "hello from ollama"}})

    transport = httpx.MockTransport(handler)
    with httpx.Client(transport=transport) as http:
        client = OllamaClient(model="llama3.2", base_url="http://localhost:11434", http_client=http)
        out = client.complete(system="sys", user="usr")

    assert out == "hello from ollama"
    assert captured["url"] == "http://localhost:11434/api/chat"
    assert captured["body"]["model"] == "llama3.2"
    assert captured["body"]["stream"] is False
