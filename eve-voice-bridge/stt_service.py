"""
Speech-to-Text service using Faster-Whisper.
Transcribes audio from microphone into text.
"""

import os
from typing import Optional
from faster_whisper import WhisperModel
import sounddevice as sd
import numpy as np


class STTConfig:
    """Configuration for STT service."""

    def __init__(self):
        self.model_size = os.getenv("WHISPER_MODEL_SIZE", "base")
        self.device = os.getenv("WHISPER_DEVICE", "auto")  # auto, cpu, or cuda
        self.sample_rate = int(os.getenv("SAMPLE_RATE", "16000"))
        self.channels = 1
        self.duration_timeout = int(os.getenv("STT_TIMEOUT", "30"))


class STTService:
    """Speech-to-Text service using Faster-Whisper."""

    def __init__(self, config: Optional[STTConfig] = None):
        self.config = config or STTConfig()
        self.model = WhisperModel(
            self.config.model_size,
            device=self.config.device,
            compute_type="int8"
        )
        self.is_listening = False

    def record_audio(self, duration: int = 5) -> np.ndarray:
        """
        Record audio from microphone.

        Args:
            duration: How many seconds to record

        Returns:
            Audio samples as numpy array (float32)
        """
        print(f"🎤 Recording for {duration} seconds...")
        audio = sd.rec(
            int(self.config.sample_rate * duration),
            samplerate=self.config.sample_rate,
            channels=self.config.channels,
            dtype=np.float32
        )
        sd.wait()  # Wait for recording to complete
        print("✓ Recording complete")
        return audio

    def transcribe(self, audio: np.ndarray, language: str = "en") -> str:
        """
        Transcribe audio to text using Faster-Whisper.

        Args:
            audio: Audio samples as numpy array
            language: Language code (e.g., 'en' for English)

        Returns:
            Transcribed text

        Raises:
            ValueError: If transcription fails
        """
        if audio is None or len(audio) == 0:
            raise ValueError("No audio data to transcribe")

        print("🔄 Transcribing audio...")
        segments, info = self.model.transcribe(
            audio,
            language=language,
            beam_size=5
        )

        # Combine all segments into one text
        text = "".join(segment.text for segment in segments).strip()

        if not text:
            raise ValueError("Transcription resulted in empty text")

        print(f"✓ Transcribed: {text}")
        return text

    def listen_and_transcribe(
        self,
        duration: int = 5,
        language: str = "en"
    ) -> str:
        """
        Record and transcribe in one call.

        Args:
            duration: Seconds to record
            language: Language code

        Returns:
            Transcribed text
        """
        audio = self.record_audio(duration)
        return self.transcribe(audio, language)

    def close(self):
        """Cleanup resources."""
        pass


def main():
    """Example usage of STT service."""
    config = STTConfig()
    print(f"STT Service configured:")
    print(f"  Model: {config.model_size}")
    print(f"  Device: {config.device}")
    print(f"  Sample Rate: {config.sample_rate}")

    stt = STTService(config)

    try:
        print("\nListen and transcribe example:")
        text = stt.listen_and_transcribe(duration=5, language="en")
        print(f"\nYou said: {text}")
    except Exception as e:
        print(f"Error: {e}")
    finally:
        stt.close()


if __name__ == "__main__":
    main()
