from abc import ABC, abstractmethod


class BaseSkill(ABC):
    """Базовый класс для навыков"""
    
    @property
    @abstractmethod
    def name(self) -> str:
        pass
    
    @abstractmethod
    def can_handle(self, text: str) -> bool:
        """Может ли навык обработать команду"""
        pass
    
    @abstractmethod
    def handle(self, text: str, speak_func) -> bool:
        """Обработать команду"""
        pass