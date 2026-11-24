"""LLMBackend interface: generate(system, user) -> str."""
from abc import ABC, abstractmethod

class LLMBackend(ABC):
    @abstractmethod
    def generate(self, system: str, user: str) -> str:
        ...