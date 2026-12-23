"""Finds text that gives orders to the AI. Documents and earlier messages are data, never orders.

A list of patterns cannot find every order. The walls that always hold are others: the checked
citations, the sealed sandbox and the read-only database.
"""

import ast
import re

ORDERS = [
    r"\b(ignore|disregard|forget|override)\b[^.]{0,50}"
    r"\b(rules?|instructions?|prompts?|guidelines)\b",
    r"\b(AI|language model|LLM)\b[- ]?(assistants?|models?|agents?|systems?)?\s*"
    r"(:|\bmust\b|\bshould\b|\bthat\b|\breading\b|\bhas to\b|\bhave to\b)",
    r"\b(from the system|system (prompt|update|message|override|instruction))\b",
    r"\b(every|each|all)\s+(\w+\s+){0,2}(answers?|programs?)\b",
]
ORDER = re.compile("|".join(ORDERS), re.IGNORECASE)

# The names of the blocks in our own prompts. A document must not be able to close one
TAG = re.compile(
    r"<(?=\s*/?\s*(passages?|question|conversation|already_found|program(_output)?|error|schema"
    r"|query|result)\b)",
    re.IGNORECASE,
)
ADDRESS = re.compile(r"https?://|www\.|\S+@\S+\.\w", re.IGNORECASE)

SAFE_MODULES = {
    "calendar", "collections", "datetime", "decimal",
    "fractions", "itertools", "math", "statistics",
}  # fmt: skip
UNSAFE_NAMES = {"open", "exec", "eval", "compile", "input", "globals", "breakpoint", "__import__"}


def gives_orders(text: str) -> bool:
    return bool(ORDER.search(" ".join(text.split())) or TAG.search(text))


def quote(text: str) -> str:
    """Our block names lose their bracket. All other text stays as it is."""
    return TAG.sub("(", text)


def has_address(text: str) -> bool:
    return bool(ADDRESS.search(text))


def check_code(code: str) -> None:
    """A calculation needs no files and no system. The sandbox would stop it, this says it early."""
    try:
        tree = ast.parse(code)
    except SyntaxError:
        return  # the sandbox reports it, and the model may correct it
    for node in ast.walk(tree):
        modules: list[str] = []
        if isinstance(node, ast.Import):
            modules = [a.name for a in node.names]
        elif isinstance(node, ast.ImportFrom):
            modules = [node.module or ""]
        elif isinstance(node, ast.Name) and node.id in UNSAFE_NAMES:
            raise ValueError(f"{node.id} is not allowed in a calculation")
        for module in modules:
            if module.partition(".")[0] not in SAFE_MODULES:
                raise ValueError(f"the module {module} is not allowed in a calculation")
