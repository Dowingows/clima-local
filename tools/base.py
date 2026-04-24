from abc import ABC, abstractmethod


class Tool(ABC):
    name: str
    keywords: list[str]

    @abstractmethod
    def execute(self, user_input: str) -> dict:
        ...

    @abstractmethod
    def build_context(self, data: dict) -> str:
        ...

    def extra(self, data: dict, user_input: str) -> str:
        return ""

    def matches(self, user_input: str) -> bool:
        lower = user_input.lower()
        return any(k in lower for k in self.keywords)
