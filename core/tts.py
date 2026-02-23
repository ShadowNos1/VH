import pyttsx3


class TTSEngine:
    def __init__(self, config: dict):
        self.engine = pyttsx3.init()
        self.engine.setProperty('rate', config.get("voice_rate", 180))
        
        # Поиск русского голоса
        voices = self.engine.getProperty('voices')
        voice_id = config.get("voice_id")
        
        if voice_id:
            self.engine.setProperty('voice', voice_id)
        else:
            for voice in voices:
                if 'russian' in voice.name.lower() or 'ru' in voice.id.lower():
                    self.engine.setProperty('voice', voice.id)
                    break
    
    def speak(self, text: str):
        """Озвучить текст (блокирующий вызов)"""
        self.engine.say(text)
        self.engine.runAndWait()