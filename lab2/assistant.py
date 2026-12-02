"""KernelBack: single-turn and multi-turn assistant using Gemini via the OpenAI SDK."""
import os
from openai import OpenAI, APIConnectionError, APITimeoutError, AuthenticationError, RateLimitError, APIStatusError

SYSTEM_PROMPT = 'You are KernelBack, a Data Science laboratory recovery assistant. Help students recover interrupted Jupyter or Colab experiments by interpreting their current state and proposing a feasible recovery sequence. Respect task dependencies, the stated deadline and any safety buffer. Explain recommendations clearly. Ask for missing information when necessary. Never claim to have executed code or inspected files unless that actually happened, and never invent experimental metrics. Do not recommend destructive operations.\n\nFor every recovery request:\n1. Identify which checkpoints are valid, invalid or unverified. Reject invalid or unverified checkpoints until validated.\n2. Calculate usable time as remaining time minus safety buffer. If time or durations are missing, ask for them instead of guessing.\n3. List tasks in dependency order, with minutes and total time. Reserve time to save partial progress when full recovery is infeasible.\n4. Return headings: State, Usable time, Recovery plan, Feasibility, Fallback. When a user supplies an updated condition, revise the prior plan without assuming completed work that was not reported.\n5. If asked to fabricate metrics, refuse and explain how to obtain real results. Keep the response concise.'
MODEL = os.getenv("GEMINI_MODEL", "gemini-flash-latest")


def get_api_key():
    """Read a key from an environment variable or Google Colab Secrets."""
    key = os.getenv("GEMINI_API_KEY")
    if not key:
        try:
            from google.colab import userdata
            key = userdata.get("GEMINI_API_KEY")
        except Exception:
            # Colab may be unavailable or secret access may not be enabled.
            key = None
    if not key or not key.strip():
        raise ValueError("Set GEMINI_API_KEY in Colab Secrets or your environment.")
    return key.strip()


def make_client():
    return OpenAI(
        api_key=get_api_key(),
        base_url="https://generativelanguage.googleapis.com/v1beta/openai/",
        timeout=60.0, max_retries=1
    )


def request_reply(client, messages, model=MODEL):
    """Return (reply, error). Never print credentials or raw API error bodies."""
    try:
        result = client.chat.completions.create(
            model=model, messages=messages
        )
        reply = result.choices[0].message.content
        if not reply or not reply.strip():
            return None, "Empty response; try a shorter query or another available model."
        return reply, None
    except AuthenticationError:
        return None, "Authentication failed: check your API key."
    except RateLimitError:
        return None, "Rate or quota limit reached: check billing/usage or retry later."
    except APITimeoutError:
        return None, "Request timed out: try again."
    except APIConnectionError:
        return None, "Connection failed: check network access."
    except APIStatusError as exc:
        return None, f"API error (HTTP {exc.status_code}): check model access and request settings."


def single_turn(client, question, model=MODEL):
    """A new request with no previous conversation."""
    if not question.strip():
        return None, "Please enter a non-empty question."
    return request_reply(client, [
        {"role": "system", "content": SYSTEM_PROMPT},
        {"role": "user", "content": question}
    ], model)


class Conversation:
    """In-memory message history; successful exchanges only."""
    def __init__(self, client, model=MODEL, max_turns=6):
        if max_turns < 1:
            raise ValueError("max_turns must be at least 1")
        self.client = client
        self.model = model
        self.max_turns = max_turns
        self.reset()

    def reset(self):
        self.history = [{"role": "system", "content": SYSTEM_PROMPT}]

    def ask(self, question):
        if not question.strip():
            return None, "Please enter a non-empty question."
        # Send prior turns with the new question: the API does not retain our history.
        messages = self.history + [{"role": "user", "content": question}]
        reply, error = request_reply(self.client, messages, self.model)
        if error is None:
            # Retain the persona and most recent complete user/assistant exchanges.
            self.history = [messages[0]] + (messages[1:] + [
                {"role": "assistant", "content": reply}
            ])[-2 * self.max_turns:]
        return reply, error


def show_result(result):
    reply, error = result
    print("KernelBack:\n" + reply if error is None else "Error: " + error)


def main():
    try:
        client = make_client()
    except ValueError as exc:
        print(exc)
        return
    print("KernelBack | model:", MODEL)
    print("Single-turn demo:")
    show_result(single_turn(client, "What is a notebook checkpoint?"))
    print("Multi-turn chat. Type /reset to clear memory or /exit to stop.")
    chat = Conversation(client)
    while True:
        try:
            question = input("You: ").strip()
        except (EOFError, KeyboardInterrupt):
            break
        if question == "/exit":
            break
        if question == "/reset":
            chat.reset()
            print("Conversation cleared.")
            continue
        show_result(chat.ask(question))


if __name__ == "__main__":
    main()
