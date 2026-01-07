# Narrator AI

An AI-powered, context-aware narrator with personality, voice (TTS), and distributed synchronization capabilities.

## Features

*   **Personality & Context:** Generates sentences using Google Gemini AI, adapting to specific categories (e.g., movement, mood) and system context.
*   **Voice:** High-quality speech synthesis using Microsoft Edge TTS (`edge-tts`), with a fallback to Google Translate TTS (`gTTS`).
*   **Caching:** Caches generated audio locally to minimize API calls and latency.
*   **Distributed Sync:** Can synchronize its "brain" (personality profile) across multiple machines via SSH/SCP.
*   **Daemon Mode:** Runs as a background service to process events or generate spontaneous thoughts.

## Setup

1.  **Install Dependencies:**
    ```bash
    pip install -r requirements.txt
    ```
    System requirements (Linux): `ffmpeg`, `aplay` (usually part of `alsa-utils`), `sshpass` (for sync).

2.  **Environment Variables:**
    Set your Gemini API key:
    ```bash
    export GEMINI_API_KEY="your_api_key_here"
    ```

3.  **Run:**
    *   **Direct Speak:**
        ```bash
        python3 narrator_ai.py --speak "Hello world"
        ```
    *   **Daemon Mode:**
        ```bash
        python3 narrator_service.py
        ```
    *   **Notification (for Daemon):**
        ```bash
        python3 narrator_ai.py --notify "Something happened"
        ```

## Files

*   `narrator_ai.py`: Core class and CLI interface.
*   `narrator_service.py`: Wrapper to run as a daemon.
*   `narrator_profile.json`: Stores the narrator's memory and cached sentences.
