# Plan: Track 001 - Local Voice Engine (Pinokio Integration)

This track focuses on creating a robust Python "Bridge" to communicate with the Echo Forge Pro service running on the Pinokio local server.

---

## Phase 1: Environment & Bridge Scaffolding [checkpoint: 368c707]

- [x] Task: Create a new directory `eve-voice-bridge` for the project. (73ab237)
- [x] Task: Initialize a new virtual environment and a `requirements.txt` file. (bb7fdc3)
- [x] Task: Add necessary libraries to `requirements.txt`, such as `httpx` for making HTTP requests and `sounddevice` for audio playback. Install dependencies. (a38af20)
- [x] Task: Create the main Python script `bridge.py`. (d4a3522)

## Phase 2: TTS Bridge Implementation (Text -> Audio) [checkpoint: bbcb1ea]

- [x] Task: In `bridge.py`, implement a function to send a POST request to the Pinokio server's Echo Forge Pro endpoint (e.g., `http://localhost:4200/tts`). This function will send the text to be synthesized. (bbcb1ea)
- [x] Task: Implement logic to receive the audio data (e.g., as a WAV file or base64 string) from the response. (bbcb1ea)
- [x] Task: Implement a function to play the received audio data using the `sounddevice` library. (bbcb1ea)
- [x] Task: Add configuration for the port number, reading from an environment variable or a config file to easily change the target port. (bbcb1ea)
- [x] Task: Write tests to verify that sending text to the bridge results in playable audio. (bbcb1ea)

## Phase 3: STT Integration (Audio -> Text) [checkpoint: fd9482b]

- [x] Task: Develop a service (`stt_service.py`) that uses `faster-whisper` to transcribe audio from the microphone. (fd9482b)
- [x] Task: Create a function in the STT service to stream the transcribed text to the main application. (fd9482b)
- [x] Task: Write tests to verify the STT service correctly transcribes spoken words. (fd9482b)

## Phase 4: Full Voice Loop Integration

- [ ] Task: Create a main controller that orchestrates the STT service and the TTS Bridge.
- [ ] Task: Implement a "wake word" or activation phrase that triggers the STT service to start listening.
- [ ] Task: Connect the transcribed text from the STT service to the EVE chat/command processing logic.
- [ ] Task: Take the response from the EVE logic and pass it to the TTS Bridge to be spoken aloud.
- [ ] Task: Write final integration tests for the complete STT -> EVE -> TTS voice loop.
