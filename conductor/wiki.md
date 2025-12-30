# EVE Project Wiki

This document contains important details, endpoints, and information about the EVE ecosystem to prevent redundant work.

## Local AI Services via Pinokio

Pinokio serves as the local server for hosting and managing critical AI models for EVE (Genki).

*   **Service:** Echo Forge Pro (Text-to-Speech / Voice Cloning)
*   **Access:** Accessed via a local HTTP endpoint managed by Pinokio.
*   **Port Number:** The port can vary, but is typically `localhost:4200` or a similar port assigned by Pinokio upon startup. The Python "Bridge" script should be configurable to target the correct port.

*   **Service:** Stable Diffusion (Image Generation)
*   **Access:** Accessed via a local HTTP endpoint managed by Pinokio.
*   **Port Number:** To be documented once set up.
