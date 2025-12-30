# Specification: Local Voice Engine (Pinokio Integration)

## 1. Introduction

This document outlines the technical specifications for implementing a local voice engine within the EVE ecosystem. The primary goal is to establish a robust, low-latency, and local-first text-to-speech (TTS) and speech-to-text (STT) capability by leveraging Pinokio as the hosting environment for Echo Forge Pro (for TTS) and Faster-Whisper (for STT).

## 2. Goals

*   Establish local, on-device voice synthesis via Echo Forge Pro (TTS).
*   Enable local, on-device voice recognition via Faster-Whisper (STT).
*   Integrate these local services with the EVE backend through a Python "Bridge" for seamless operation.
*   Ensure the voice loop is responsive and reliable.

## 3. Architecture

The voice engine will consist of the following components:

*   **Pinokio Server:** Acts as the local host for Echo Forge Pro and potentially Faster-Whisper models. It exposes HTTP endpoints for TTS and STT functionalities.
*   **Echo Forge Pro:** A local TTS service running within Pinokio, responsible for converting text into speech, including voice cloning capabilities.
*   **Faster-Whisper:** A local STT service responsible for transcribing spoken audio into text. It will run either as a standalone Python process or integrated within Pinokio if supported.
*   **Python Bridge (`eve-voice-bridge`):** A Python application responsible for:
    *   Sending text commands to Echo Forge Pro's HTTP endpoint.
    *   Receiving audio data from Echo Forge Pro.
    *   Playing back audio received from Echo Forge Pro.
    *   Capturing audio from the microphone.
    *   Sending captured audio to Faster-Whisper for transcription.
    *   Relaying transcribed text to the EVE backend/command processor.
*   **EVE Backend:** Will consume transcribed text from the Python Bridge and provide text responses for speech synthesis.

## 4. Functional Requirements

### 4.1 Text-to-Speech (TTS)

*   **FR-TTS-001:** The Python Bridge shall be able to send text to Echo Forge Pro (via Pinokio's HTTP endpoint).
*   **FR-TTS-002:** The Python Bridge shall receive synthesized audio data from Echo Forge Pro.
*   **FR-TTS-003:** The Python Bridge shall be able to play back the received audio data through the system's default audio output.
*   **FR-TTS-004:** The TTS process shall support a configurable voice (e.g., specific cloned voice).

### 4.2 Speech-to-Text (STT)

*   **FR-STT-001:** The Python Bridge shall be able to capture audio from the user's microphone.
*   **FR-STT-002:** The Python Bridge shall utilize Faster-Whisper to transcribe captured audio into text.
*   **FR-STT-003:** The STT service shall support real-time or near-real-time transcription.
*   **FR-STT-004:** The Python Bridge shall relay the transcribed text to the EVE backend for processing.

### 4.3 Integration & Voice Loop

*   **FR-INT-001:** The Python Bridge shall manage the full voice interaction loop (STT -> EVE Backend -> TTS).
*   **FR-INT-002:** The voice loop shall be activatable by a configurable wake word or activation phrase.
*   **FR-INT-003:** The Python Bridge shall handle communication failures with the Pinokio server gracefully.
*   **FR-INT-004:** The Python Bridge shall provide a configurable endpoint for the Pinokio server (port, host).

## 5. Non-Functional Requirements

*   **NFR-PERF-001:** The overall latency for the voice loop (STT to TTS response) shall be minimized for a natural conversational experience.
*   **NFR-SEC-001:** All local communications between components (Bridge to Pinokio) shall be secure.
*   **NFR-USBL-001:** The Python Bridge shall be easy to configure and deploy.
*   **NFR-USBL-002:** The voice engine should provide clear audio feedback to the user.

## 6. Open Questions / To Be Determined

*   Exact HTTP endpoints exposed by Pinokio for Echo Forge Pro and Faster-Whisper.
*   Optimal Faster-Whisper model size for performance vs. accuracy.
*   Specific error handling strategies for connection issues with Pinokio.
