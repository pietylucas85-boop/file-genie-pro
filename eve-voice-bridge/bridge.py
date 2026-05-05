"""
Python bridge for EVE voice services.
Handles text-to-speech (TTS) via Echo Forge Pro and speech-to-text (STT) via Faster-Whisper.
"""

import os
import base64
from io import BytesIO
import httpx
import sounddevice as sd
import numpy as np
import pyttsx3
from typing import Optional


class VoiceBridgeConfig:
    """Configuration for the voice bridge."""

    def __init__(self):
        self.pinokio_host = os.getenv("PINOKIO_HOST", "localhost")
        self.pinokio_port = int(os.getenv("PINOKIO_PORT", "4200"))
        self.tts_endpoint = f"http://{self.pinokio_host}:{self.pinokio_port}/tts"
        self.stt_endpoint = f"http://{self.pinokio_host}:{self.pinokio_port}/stt"
        self.timeout = int(os.getenv("PINOKIO_TIMEOUT", "30"))
        self.sample_rate = int(os.getenv("SAMPLE_RATE", "22050"))


class TTSBridge:
    """Handles text-to-speech via Echo Forge Pro running on Pinokio."""

    def __init__(self, config: Optional[VoiceBridgeConfig] = None):
        self.config = config or VoiceBridgeConfig()
        self.client = httpx.Client(timeout=self.config.timeout)

    def synthesize(self, text: str, voice: str = "default") -> bytes:
        """
        Send text to Echo Forge Pro and receive synthesized audio.

        Args:
            text: Text to synthesize
            voice: Voice name/ID to use (default voice if not specified)

        Returns:
            Audio data as bytes (WAV format)

        Raises:
            httpx.HTTPError: If the request to Pinokio fails
        """
        payload = {
            "text": text,
            "voice": voice
        }

        response = self.client.post(
            self.config.tts_endpoint,
            json=payload
        )
        response.raise_for_status()

        data = response.json()

        # Handle audio data - could be base64 encoded or raw bytes
        if "audio" in data:
            audio_data = data["audio"]
            if isinstance(audio_data, str):
                # Decode base64 if needed
                return base64.b64decode(audio_data)
            else:
                return audio_data

        raise ValueError("No audio data in response from Echo Forge Pro")

    def close(self):
        """Close the HTTP client."""
        self.client.close()


class AudioPlayer:
    """Handles audio playback using sounddevice."""

    def __init__(self, sample_rate: int = 22050):
        self.sample_rate = sample_rate

    def play_wav(self, audio_data: bytes):
        """
        Play audio data from WAV bytes.

        Args:
            audio_data: WAV file as bytes
        """
        # Read WAV file from bytes
        audio_stream = BytesIO(audio_data)

        # Simple WAV header parsing to extract audio
        audio_stream.seek(0)
        wav_header = audio_stream.read(44)

        # Extract audio samples (assumes 16-bit PCM)
        audio_samples = np.frombuffer(audio_stream.read(), dtype=np.int16)

        # Normalize to float32 for sounddevice
        audio_float = audio_samples.astype(np.float32) / 32768.0

        # Play the audio
        sd.play(audio_float, samplerate=self.sample_rate, blocking=True)

    def play_numpy(self, audio_array: np.ndarray, sample_rate: Optional[int] = None):
        """
        Play audio from a numpy array.

        Args:
            audio_array: Audio samples as numpy array (float32, range -1.0 to 1.0)
            sample_rate: Sample rate (uses instance sample_rate if not provided)
        """
        rate = sample_rate or self.sample_rate
        sd.play(audio_array, samplerate=rate, blocking=True)


class TTSLocal:
    """Handles text-to-speech using pyttsx3 (local, no network dependency)."""

    def __init__(self, rate: int = 150):
        self.engine = pyttsx3.init()
        self.engine.setProperty("rate", rate)

    def speak(self, text: str, blocking: bool = True):
        """
        Synthesize and speak text.

        Args:
            text: Text to speak
            blocking: Wait for speech to finish before returning
        """
        self.engine.say(text)
        if blocking:
            self.engine.runAndWait()
        else:
            self.engine.startLoop(False)
            self.engine.iterate()
            self.engine.endLoop()

    def set_rate(self, rate: int):
        """Set speech rate (words per minute)."""
        self.engine.setProperty("rate", rate)

    def set_volume(self, volume: float):
        """Set volume (0.0 to 1.0)."""
        self.engine.setProperty("volume", volume)

    def close(self):
        """Stop the engine."""
        try:
            self.engine.stop()
        except:
            pass


def main():
    """Example usage of the voice bridge."""
    config = VoiceBridgeConfig()
    print(f"Voice Bridge configured:")
    print(f"  Pinokio: {config.pinokio_host}:{config.pinokio_port}")
    print(f"  Sample Rate: {config.sample_rate}")

    # Use local TTS
    tts_local = TTSLocal()

    try:
        print("\n🔊 Testing local TTS:")
        text = "Hello, this is a test of the voice bridge."
        print(f"Speaking: '{text}'")
        tts_local.speak(text)
        print("✓ Done!")
    except Exception as e:
        print(f"Error: {e}")
    finally:
        tts_local.close()


if __name__ == "__main__":
    main()