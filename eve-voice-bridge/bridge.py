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


def main():
    """Example usage of the voice bridge."""
    config = VoiceBridgeConfig()
    print(f"Voice Bridge configured:")
    print(f"  Pinokio: {config.pinokio_host}:{config.pinokio_port}")
    print(f"  TTS Endpoint: {config.tts_endpoint}")
    print(f"  STT Endpoint: {config.stt_endpoint}")

    # Example: synthesize and play text
    tts = TTSBridge(config)
    player = AudioPlayer(sample_rate=config.sample_rate)

    try:
        print("\nSynthesizing: 'Hello, this is a test.'")
        audio_data = tts.synthesize("Hello, this is a test.")
        print(f"Received {len(audio_data)} bytes of audio")

        print("Playing audio...")
        player.play_wav(audio_data)
        print("Done!")
    except Exception as e:
        print(f"Error: {e}")
    finally:
        tts.close()


if __name__ == "__main__":
    main()