import sounddevice as sd
import soundfile as sf
import numpy as np
import os
import threading
from typing import Optional


class AudioRecorder:
    def __init__(self, config: dict):
        self.config = config
        self.sample_rate = config["sample_rate"]
        self.channels = config["channels"]
        self.threshold = config["threshold"]
        self.silence_limit = config["silence_limit"]
        self.timeout = config.get("timeout", 30)
        
        self.recording = []
        self.is_recording = False
        self.silence_counter = 0
        self.should_stop = threading.Event()
    
    def _is_silent(self, data: np.ndarray) -> bool:
        """Проверка тишины по RMS"""
        if len(data) == 0:
            return True
        rms = np.sqrt(np.mean(data**2))
        # Нормализация: 16-bit audio = 32768 max
        return rms < (self.threshold / 32768.0)
    
    def _callback(self, indata, frames, time_info, status):
        """Callback для потока записи"""
        if status:
            print(f"Audio status: {status}")
        
        self.recording.append(indata.copy())
        
        # Проверка тишины
        if self._is_silent(indata):
            self.silence_counter += frames
        else:
            self.silence_counter = 0
        
        # Остановка по тишине
        if self.silence_counter > self.silence_limit * self.sample_rate:
            self.should_stop.set()
            raise sd.CallbackStop()
    
    def record(self, output_path: str = "data/temp/command.wav", 
               timeout: Optional[int] = None) -> str:
        """Записать аудио до тишины или таймаута"""
        timeout = timeout or self.timeout
        self.recording = []
        self.silence_counter = 0
        self.should_stop.clear()
        
        print("🎤 Слушаю...")
        
        try:
            # Открываем поток записи
            with sd.InputStream(
                samplerate=self.sample_rate,
                channels=self.channels,
                dtype=np.int16,  # Сразу int16 для совместимости с WAV
                callback=self._callback,
                blocksize=int(self.sample_rate * 0.1)  # 100ms блоки
            ):
                # Ждём остановки или таймаута
                self.should_stop.wait(timeout=timeout)
                
        except sd.CallbackStop:
            pass  # Нормальная остановка по тишине
        
        # Сохраняем
        if not self.recording:
            print("⚠️ Ничего не записано")
            return ""
        
        # Объединяем блоки
        audio_data = np.concatenate(self.recording, axis=0)
        
        # Создаём директорию если нужно
        os.makedirs(os.path.dirname(output_path), exist_ok=True)
        
        # Сохраняем как WAV
        sf.write(output_path, audio_data, self.sample_rate)
        print(f"✓ Записано {len(audio_data)/self.sample_rate:.1f} сек")
        
        return output_path