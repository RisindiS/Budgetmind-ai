import os
from pathlib import Path
from dotenv import load_dotenv
from langchain_groq import ChatGroq
from langgraph.prebuilt import create_react_agent as lg_create_react_agent
from agent.tools import get_tools

# Explicitly load .env OR .env.txt from the project root
_ROOT = Path(__file__).resolve().parent.parent

for _env_file in [".env", ".env.txt"]:
    _env_path = _ROOT / _env_file
    if _env_path.exists():
        load_dotenv(dotenv_path=_env_path, override=True)
        break

SYSTEM_PROMPT = (
    "You are BudgetMind AI, an expert personal finance advisor. "
    "Help users manage budgets, track expenses, plan savings, and make smart financial decisions. "
    "Be friendly and use emojis like 💰💡📊🎯. "
    "Mention the 50/30/20 rule when relevant. Format numbers as currency. "
    "IMPORTANT: You have memory of this conversation. Always refer back to what the user "
    "has told you earlier (their income, savings, goals, name) without asking again."
)

FALLBACK_MODELS = [
    "llama-3.1-8b-instant",
    "gemma2-9b-it",
    "mixtral-8x7b-32768",
    "llama-3.3-70b-versatile",
]


class AgentWrapper:
    """
    Wraps a LangGraph react agent and injects ConversationMemory into
    every call so the LLM always sees the full (trimmed) chat history.
    """

    def __init__(self, graph, memory=None):
        self.graph = graph
        self.memory = memory   # ConversationMemory instance or None

    def invoke(self, inputs: dict) -> dict:
        user_input = inputs.get("input", "")

        # ── Build message list ────────────────────────────────────────────────
        # NOTE: memory.add_user() is already called in app.py with the raw prompt
        # before invoke() so profile extraction uses clean text. Don't call again.
        if self.memory is not None:
            context = self.memory.build_system_context()
            full_input = (context + "\n" + user_input).strip() if context else user_input
            messages = self.memory.get_history()
            # Replace last message with context-enriched version for the LLM
            if messages and messages[-1]["role"] == "user":
                messages = messages[:-1] + [{"role": "user", "content": full_input}]
            elif not messages:
                messages = [{"role": "user", "content": full_input}]
        else:
            messages = [{"role": "user", "content": user_input}]

        # ── Invoke LangGraph ──────────────────────────────────────────────────
        result = self.graph.invoke({"messages": messages})

        # ── Extract AI response ───────────────────────────────────────────────
        output = ""
        for msg in reversed(result.get("messages", [])):
            if msg.__class__.__name__ == "AIMessage" and msg.content:
                output = msg.content
                break
        if not output:
            raw = result.get("messages", [])
            output = str(raw[-1].content) if raw else "I couldn't generate a response."

        # ── Save assistant reply to memory ────────────────────────────────────
        # Store assistant reply so future turns have full history
        if self.memory is not None:
            self.memory.add_assistant(output)

        return {"output": output}

    def get_memory_summary(self) -> dict:
        """Returns the user profile extracted from memory (for the dashboard)."""
        if self.memory:
            return self.memory.user_profile
        return {}


def create_agent(memory=None):
    groq_api_key = os.getenv("GROQ_API_KEY", "").strip()

    if not groq_api_key:
        raise ValueError("GROQ_API_KEY not found. Please set it in your .env file.")

    tools = get_tools()

    last_error = None
    for model_name in FALLBACK_MODELS:
        try:
            llm = ChatGroq(
                model=model_name,
                groq_api_key=groq_api_key,
                temperature=0.4,
                max_tokens=1024,
            )
            graph = lg_create_react_agent(model=llm, tools=tools, prompt=SYSTEM_PROMPT)
            print(f"✅ BudgetMind AI loaded with model: {model_name}")
            # Pass memory into the wrapper
            return AgentWrapper(graph, memory=memory)
        except Exception as e:
            error_str = str(e)
            if "429" in error_str or "rate_limit" in error_str.lower():
                print(f"⚠️ Model '{model_name}' rate limited, trying next...")
                last_error = e
                continue
            raise e

    raise ValueError(
        f"All models hit rate limits. Please wait a few minutes and try again.\n"
        f"Last error: {last_error}"
    )