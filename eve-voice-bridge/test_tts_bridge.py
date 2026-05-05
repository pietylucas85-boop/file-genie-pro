"""
Tests for the TTS Bridge implementation.
"""

import pytest
from unittest.mock import Mock, patch, MagicMock
from bridge import VoiceBridgeConfig, TTSBridge, AudioPlayer
import numpy as np


class TestVoiceBridgeConfig:
    """Tests for configuration management."""

    def test_default_config(self):
        """Test default configuration values."""
        with patch.dict('os.environ', {}, clear=True):
            config = VoiceBridgeConfig()
            assert config.pinokio_host == "localhost"
            assert config.pinokio_port == 4200
            assert config.timeout == 30
            assert config.sample_rate == 22050

    def test_env_var_config(self):
        """Test configuration from environment variables."""
        env_vars = {
            "PINOKIO_HOST": "192.168.1.100",
            "PINOKIO_PORT": "5000",
            "PINOKIO_TIMEOUT": "60",
            "SAMPLE_RATE": "44100"
        }
        with patch.dict('os.environ', env_vars):
            config = VoiceBridgeConfig()
            assert config.pinokio_host == "192.168.1.100"
            assert config.pinokio_port == 5000
            assert config.timeout == 60
            assert config.sample_rate == 44100

    def test_endpoint_construction(self):
        """Test that endpoints are constructed correctly."""
        with patch.dict('os.environ', {"PINOKIO_HOST": "test.local", "PINOKIO_PORT": "9000"}):
            config = VoiceBridgeConfig()
            assert config.tts_endpoint == "http://test.local:9000/tts"
            assert config.stt_endpoint == "http://test.local:9000/stt"


class TestTTSBridge:
    """Tests for TTS Bridge functionality."""

    @patch('bridge.httpx.Client')
    def test_synthesize_with_wav_response(self, mock_client_class):
        """Test TTS synthesis with WAV audio in response."""
        mock_client = MagicMock()
        mock_client_class.return_value = mock_client

        # Mock successful response with base64 audio
        mock_response = Mock()
        mock_response.json.return_value = {
            "audio": "UklGRiYAAABXQVZFZm10IBAAAAABAAEAQB8AAAB9AAACABAAZGF0YQIAAAAAAAA="
        }
        mock_response.raise_for_status = Mock()
        mock_client.post.return_value = mock_response

        config = VoiceBridgeConfig()
        bridge = TTSBridge(config)

        audio_data = bridge.synthesize("Hello, world!")

        assert isinstance(audio_data, bytes)
        assert len(audio_data) > 0
        mock_client.post.assert_called_once()

    @patch('bridge.httpx.Client')
    def test_synthesize_with_voice_parameter(self, mock_client_class):
        """Test that voice parameter is passed correctly."""
        mock_client = MagicMock()
        mock_client_class.return_value = mock_client

        mock_response = Mock()
        mock_response.json.return_value = {"audio": "dGVzdA=="}
        mock_response.raise_for_status = Mock()
        mock_client.post.return_value = mock_response

        config = VoiceBridgeConfig()
        bridge = TTSBridge(config)

        bridge.synthesize("Test", voice="custom_voice")

        call_args = mock_client.post.call_args
        assert call_args[1]["json"]["voice"] == "custom_voice"

    @patch('bridge.httpx.Client')
    def test_synthesize_no_audio_data(self, mock_client_class):
        """Test error when response has no audio data."""
        mock_client = MagicMock()
        mock_client_class.return_value = mock_client

        mock_response = Mock()
        mock_response.json.return_value = {"status": "success"}
        mock_response.raise_for_status = Mock()
        mock_client.post.return_value = mock_response

        config = VoiceBridgeConfig()
        bridge = TTSBridge(config)

        with pytest.raises(ValueError, match="No audio data"):
            bridge.synthesize("Test")

    def test_bridge_close(self):
        """Test that bridge properly closes HTTP client."""
        with patch('bridge.httpx.Client') as mock_client_class:
            mock_client = MagicMock()
            mock_client_class.return_value = mock_client

            bridge = TTSBridge()
            bridge.close()

            mock_client.close.assert_called_once()


class TestAudioPlayer:
    """Tests for audio playback functionality."""

    def test_player_initialization(self):
        """Test AudioPlayer initialization."""
        player = AudioPlayer(sample_rate=44100)
        assert player.sample_rate == 44100

    def test_default_sample_rate(self):
        """Test default sample rate."""
        player = AudioPlayer()
        assert player.sample_rate == 22050

    @patch('bridge.sd.play')
    def test_play_numpy(self, mock_sd_play):
        """Test playing audio from numpy array."""
        player = AudioPlayer(sample_rate=22050)
        audio_array = np.array([0.1, 0.2, 0.3], dtype=np.float32)

        player.play_numpy(audio_array)

        mock_sd_play.assert_called_once()
        args, kwargs = mock_sd_play.call_args
        assert kwargs["samplerate"] == 22050

    @patch('bridge.sd.play')
    def test_play_numpy_custom_rate(self, mock_sd_play):
        """Test playing numpy array with custom sample rate."""
        player = AudioPlayer(sample_rate=22050)
        audio_array = np.array([0.1], dtype=np.float32)

        player.play_numpy(audio_array, sample_rate=44100)

        args, kwargs = mock_sd_play.call_args
        assert kwargs["samplerate"] == 44100


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
