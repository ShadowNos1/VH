from faster_whisper import WhisperModel
import os


class WhisperSTT:
    def __init__(self, config: dict):
        self.model_size = config["whisper_size"]
        self.device = config.get("whisper_device", "cpu")
        self.compute_type = config.get("whisper_compute_type", "int8")
        self.language = "ru"
        
        print(f"Загрузка Whisper {self.model_size}...")
        self.model = WhisperModel(
            self.model_size,
            device=self.device,
            compute_type=self.compute_type
        )
        print("Whisper готов")
    
    def transcribe(self, audio_path: str) -> str:
        """Распознать речь из файла"""
        if not os.path.exists(audio_path):
            return ""
        
        segments, info = self.model.transcribe(
            audio_path,
            language=self.language,
            beam_size=5,
            vad_filter=True
        )
        
        text = " ".join([seg.text for seg in segments]).strip()
        return text