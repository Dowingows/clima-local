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


def find_tool(user_input: str) -> Tool | None:
    for tool in TOOLS:
        if tool.matches(user_input):
            return tool
    return None


def run(user_input: str) -> str:
    tool = find_tool(user_input)

    if tool is None:
        return clean_output(call_llm(user_input))

    print(f"[tool: {tool.name}]", flush=True)
    data    = tool.execute(user_input)
    context = tool.build_context(data)
    extra   = tool.extra(data, user_input)

    prompt = PROMPT_TEMPLATE.format(
        context=context,
        extra=extra,
        user_input=user_input,
    )

    return clean_output(call_llm(prompt))
