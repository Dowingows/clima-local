from tools import TOOLS
from tools.base import Tool
from core.llm import call_llm
from core.cleaner import clean_output

PROMPT_TEMPLATE = """Responda de forma direta e objetiva.

REGRAS:
- máximo 2 frases
- sem explicações longas
- use os dados abaixo como verdade

DADOS:
{context}
{extra}

PERGUNTA:
{user_input}
"""


def find_tools(user_input: str) -> list[Tool]:
    return [tool for tool in TOOLS if tool.matches(user_input)]


def run(user_input: str) -> str:
    tools = find_tools(user_input)

    if not tools:
        return clean_output(call_llm(user_input))

    contexts = []
    extras   = []

    for tool in tools:
        print(f"[tool: {tool.name}]", flush=True)
        data = tool.execute(user_input)
        contexts.append(tool.build_context(data))
        extra = tool.extra(data, user_input)
        if extra:
            extras.append(extra)

    prompt = PROMPT_TEMPLATE.format(
        context="\n".join(contexts),
        extra="\n".join(extras),
        user_input=user_input,
    )

    return clean_output(call_llm(prompt))
