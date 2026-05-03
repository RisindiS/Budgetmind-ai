"""
memory.py – Conversation memory for BudgetMind AI

Uses a simple sliding-window list so the agent remembers the last
MAX_TURNS exchanges without needing LangChain memory classes
(compatible with the LangGraph AgentWrapper in core.py).
"""

MAX_TURNS = 10          # keep last 10 user/assistant pairs (20 messages)
MAX_SUMMARY_TURNS = 5   # after this many turns, prepend a context summary


class ConversationMemory:
    """
    Stores chat history as a list of {"role": ..., "content": ...} dicts.
    Automatically trims to MAX_TURNS pairs so context never overflows.
    Also maintains a 'user profile' extracted from the conversation
    (income, savings, goals, name) so the agent always has context.
    """

    def __init__(self):
        self.history: list[dict] = []
        self.user_profile: dict = {
            "name": None,
            "income": None,
            "savings": None,
            "goals": [],
            "currency": "LKR",
        }

    # ── Core operations ───────────────────────────────────────────────────────

    def add_user(self, content: str):
        self.history.append({"role": "user", "content": content})
        self._extract_profile(content)
        self._trim()

    def add_assistant(self, content: str):
        self.history.append({"role": "assistant", "content": content})
        self._trim()

    def get_history(self) -> list[dict]:
        """Returns the trimmed message list ready to send to the LLM."""
        return list(self.history)

    def clear(self):
        self.history = []
        self.user_profile = {
            "name": None,
            "income": None,
            "savings": None,
            "goals": [],
            "currency": "LKR",
        }

    # ── Profile injection ─────────────────────────────────────────────────────

    def build_system_context(self) -> str:
        """
        Returns a short context string to prepend to every agent call
        so the agent always knows the user's key financials even if
        they were mentioned many turns ago.
        """
        p = self.user_profile
        parts = []
        if p["name"]:
            parts.append(f"User's name: {p['name']}")
        if p["income"]:
            parts.append(f"Monthly income: {p['income']:,.2f} {p['currency']}")
        if p["savings"]:
            parts.append(f"Monthly savings: {p['savings']:,.2f} {p['currency']}")
        if p["goals"]:
            parts.append(f"Known goals: {', '.join(p['goals'])}")
        if parts:
            return "[Remembered context]\n" + "\n".join(parts) + "\n"
        return ""

    # ── Private helpers ───────────────────────────────────────────────────────

    def _trim(self):
        """Keep only the last MAX_TURNS * 2 messages."""
        max_msgs = MAX_TURNS * 2
        if len(self.history) > max_msgs:
            self.history = self.history[-max_msgs:]

    def _extract_profile(self, text: str):
        """
        Keyword extraction to update the user profile from chat input.
        Fixed: savings regex won't fire on goal amounts, questions won't be saved as goals.
        """
        import re

        t = text.lower()

        # Income — only when user explicitly states their income/salary
        m = re.search(r"(?:my income|my salary|i earn|i make|salary is|income is)[^\d]*?([\d,]+)", t)
        if m:
            try:
                self.user_profile["income"] = float(m.group(1).replace(",", ""))
            except ValueError:
                pass

        # Savings — only when user states their monthly savings explicitly
        # Avoid matching "save for X" or "saving for X" (goal statements)
        m = re.search(r"(?:my savings|i save|savings is|savings are|monthly savings)[^\d]*?([\d,]+)", t)
        if m:
            try:
                self.user_profile["savings"] = float(m.group(1).replace(",", ""))
            except ValueError:
                pass

        # Goals — extract BEFORE name so "I am planning to..." doesn't pollute name
        # Skip questions (ending with ?)
        is_question = text.strip().endswith("?")
        goal_keywords = ["trip", "travel", "buy", "purchase", "save for", "want to", "planning to", "fund", "invest in"]
        if not is_question:
            for kw in goal_keywords:
                if kw in t and len(text) < 200:
                    goal = text.strip()[:80]
                    if goal not in self.user_profile["goals"]:
                        self.user_profile["goals"].append(goal)
                        if len(self.user_profile["goals"]) > 5:
                            self.user_profile["goals"] = self.user_profile["goals"][-5:]
                    break  # only add message once even if multiple keywords match

        # Name — ONLY match strict name introduction phrases
        # Must NOT match "I am planning/going/trying..." etc.
        NOT_NAMES = {"planning", "going", "trying", "working", "thinking", "looking",
                     "hoping", "saving", "spending", "investing", "earning", "making",
                     "a", "an", "the", "not", "now", "new", "just", "also"}
        m = re.search(r"(?:my name is|call me|i(?:'m| am) called)\s+([a-z]+)", t)
        if m:
            candidate = m.group(1).strip()
            if candidate not in NOT_NAMES and len(candidate) > 1:
                self.user_profile["name"] = candidate.title()
        # Also catch plain "my name is X"
        if not self.user_profile["name"]:
            m = re.search(r"my name(?:'s| is)\s+([a-z]+)", t)
            if m:
                candidate = m.group(1).strip()
                if candidate not in NOT_NAMES and len(candidate) > 1:
                    self.user_profile["name"] = candidate.title()


def get_memory() -> ConversationMemory:
    """Factory function — called by app.py to create a fresh memory instance."""
    return ConversationMemory()