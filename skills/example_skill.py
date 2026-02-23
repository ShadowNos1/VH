from skills.skill_base import BaseSkill


class ExampleSkill(BaseSkill):
    @property
    def name(self) -> str:
        return "example"
    
    def can_handle(self, text: str) -> bool:
        return "пример" in text.lower()
    
    def handle(self, text: str, speak_func) -> bool:
        speak_func("Это пример навыка")
        return True