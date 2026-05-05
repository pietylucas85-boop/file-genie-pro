"""
Tests for the STT service.
"""

import pytest
from unittest.mock import Mock, patch, MagicMock
import numpy as np
from stt_service import STTConfig, STTService


class TestSTTConfig:
    """Tests for STT configuration."""

    def test_default_config(self):
        """Test default configuration values."""
        with patch.dict('os.environ', {}, clear=True):
            config = STTConfig()
            assert config.model_size == "base"
            assert config.device == "auto"
            assert config.sample_rate == 16000
            assert config.channels == 1

    def test_env_var_config(self):
        """Test configuration from environment variables."""
        env_vars = {
            "WHISPER_MODEL_SIZE": "small",
            "WHISPER_DEVICE": "cuda",
            "SAMPLE_RATE": "44100",
            "STT_TIMEOUT": "60"
        }
        with patch.dict('os.environ', env_vars):
            config = STTConfig()
            assert config.model_size == "small"
            assert config.device == "cuda"
            assert config.sample_rate == 44100
            assert config.duration_timeout == 60


class TestSTTService:
    """Tests for STT service functionality."""

    @patch('stt_service.WhisperModel')
    @patch('stt_service.sd.rec')
    @patch('stt_service.sd.wait')
    def test_record_audio(self, mock_wait, mock_rec, mock_whisper):
        """Test audio recording."""
        mock_audio = np.array([0.1, 0.2, 0.3], dtype=np.float32)
        mock_rec.return_value = mock_audio

        config = STTConfig()
        stt = STTService(config)
        audio = stt.record_audio(duration=3)

        assert audio is not None
        mock_rec.assert_called_once()
        mock_wait.assert_called_once()

    @patch('stt_service.WhisperModel')
    def test_transcribe_empty_audio(self, mock_whisper_model):
        """Test error handling for empty audio."""
        config = STTConfig()
        stt = STTService(config)

        with pytest.raises(ValueError, match="No audio data"):
            stt.transcribe(np.array([]))

    @patch('stt_service.WhisperModel')
    @patch('stt_service.sd.rec')
    @patch('stt_service.sd.wait')
    def test_listen_and_transcribe(self, mock_wait, mock_rec, mock_whisper_model):
        """Test full listen and transcribe pipeline."""
        mock_audio = np.array([0.1, 0.2, 0.3], dtype=np.float32)
        mock_rec.return_value = mock_audio

        mock_model = MagicMock()
        mock_segment = MagicMock()
        mock_segment.text = "Hello world"
        mock_model.transcribe.return_value = ([mock_segment], MagicMock())
        mock_whisper_model.return_value = mock_model

        config = STTConfig()
        stt = STTService(config)
        text = stt.listen_and_transcribe(duration=3, language="en")

        assert "Hello world" in text
        mock_rec.assert_called_once()
        mock_model.transcribe.assert_called_once()


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
