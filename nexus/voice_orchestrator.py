"""
Voice Orchestrator for EVE Nexus Phase 3.
Integrates STT (faster-whisper) -> Nexus -> TTS (pyttsx3).
Creates a complete end-to-end voice loop.
"""

import sys
import os
from pathlib import Path
from typing import Optional, Dict, Any

# Add parent directory to path for imports
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))
sys.path.insert(0, str(project_root / "eve-voice-bridge"))

from nexus import EVENextus

# Try to import voice bridge components
try:
    from stt_service import STTService, STTConfig
except ImportError:
    STTService = None
    STTConfig = None

try:
    from bridge import TTSLocal
except ImportError:
    TTSLocal = None


class VoiceOrchestrator:
    """
    Complete voice orchestration system.
    STT -> Nexus -> TTS
    """

    def __init__(self):
        print("[VOICE] Initializing EVE Voice Orchestrator...")

        # Initialize Nexus (orchestration core)
        self.nexus = EVENextus()
        print("[VOICE] [OK] Nexus initialized")

        # Initialize STT (speech-to-text)
        self.stt = None
        if STTService and STTConfig:
            try:
                stt_config = STTConfig()
                self.stt = STTService(stt_config)
                print("[VOICE] [OK] STT service initialized (Faster-Whisper)")
            except Exception as e:
                print(f"[VOICE] [WARN] STT failed to initialize: {e}")
        else:
            print("[VOICE] [WARN] STT module not available")

        # Initialize TTS (text-to-speech)
        self.tts = None
        if TTSLocal:
            try:
                self.tts = TTSLocal(rate=150)
                print("[VOICE] [OK] TTS service initialized (pyttsx3)")
            except Exception as e:
                print(f"[VOICE] [WARN] TTS failed to initialize: {e}")
        else:
            print("[VOICE] [WARN] TTS module not available")

        print("[VOICE] Ready for voice commands.\n")

    def listen_and_process(self, duration: int = 5, language: str = "en") -> Optional[Dict[str, Any]]:
        """
        Complete voice loop: Listen -> Transcribe -> Route -> Execute -> Speak.

        Args:
            duration: How long to listen (seconds)
            language: Language for STT

        Returns:
            Result dict with task info and output
        """
        if not self.stt:
            print("[ERROR] STT not initialized")
            return None

        print(f"[VOICE] [LISTEN] Listening for {duration}s...")

        try:
            # Step 1: Listen and transcribe (STT)
            voice_command = self.stt.listen_and_transcribe(
                duration=duration,
                language=language
            )

            if not voice_command or voice_command.strip() == "":
                print("[VOICE] [WARN] No speech detected")
                return None

            print(f"[VOICE] Heard: '{voice_command}'")

            # Step 2: Route and execute (Nexus)
            print("[VOICE] [ROUTE] Processing through EVE Nexus...")
            result = self.nexus.process_voice_command(voice_command)

            # Step 3: Speak response (TTS)
            if self.tts and result.get("status") == "complete":
                response_text = result.get("result", {}).get("output", "Task completed")
                print(f"[VOICE] [SPEAK] Speaking response...")
                self.tts.speak(response_text, blocking=True)
            elif self.tts and result.get("error"):
                error_msg = f"Error: {result['error']}"
                print(f"[VOICE] [SPEAK] Speaking error...")
                self.tts.speak(error_msg, blocking=True)

            return result

        except KeyboardInterrupt:
            print("\n[VOICE] Interrupted by user")
            return None
        except Exception as e:
            print(f"[VOICE] Error: {e}")
            if self.tts:
                self.tts.speak(f"An error occurred: {str(e)}", blocking=True)
            return None

    def interactive_mode(self, max_iterations: int = 10):
        """
        Run in interactive mode - continuous listening.

        Args:
            max_iterations: Max voice commands before exit
        """
        print("\n" + "="*60)
        print("EVE NEXUS - INTERACTIVE VOICE MODE")
        print("="*60)
        print("Say voice commands to control EVE Nexus.")
        print("Examples:")
        print("  * 'HR, I need to hire someone'")
        print("  * 'Engineering, fix the authentication bug'")
        print("  * 'Sales, generate a proposal'")
        print("  * 'Finance, forecast Q3 budget'")
        print("  * 'QA, validate the release'")
        print("\nPress Ctrl+C to exit.\n")

        iteration = 0
        while iteration < max_iterations:
            iteration += 1
            print(f"\n[Command {iteration}/{max_iterations}]")
            result = self.listen_and_process(duration=5)

            if result:
                print(f"\n[Result] Status: {result.get('status')}")
                if result.get("result", {}).get("output"):
                    print(f"[Result] Output: {result['result']['output']}")

    def process_text_command(self, command: str) -> Dict[str, Any]:
        """
        Process a text command directly (for testing).

        Args:
            command: Voice command as text

        Returns:
            Result dict from Nexus
        """
        print(f"[TEXT] Processing: '{command}'")
        result = self.nexus.process_voice_command(command)

        if self.tts and result.get("status") == "complete":
            response = result.get("result", {}).get("output", "Done")
            print(f"[TEXT] Response: {response}")
            print("[TEXT] Would speak: " + response)

        return result

    def test_all_departments(self):
        """
        Test routing to all departments with sample commands.
        """
        print("\n" + "="*60)
        print("EVE NEXUS - DEPARTMENT TEST")
        print("="*60)

        test_commands = [
            ("HR", "I need to hire a new engineer"),
            ("Sales", "Generate a proposal for the Acme account"),
            ("Engineering", "Fix the bug in the authentication system"),
            ("Finance", "Forecast Q3 budget"),
            ("QA", "Validate the release candidate"),
        ]

        for dept, task in test_commands:
            command = f"{dept}, {task}"
            print(f"\n[TEST] {command}")
            result = self.process_text_command(command)
            print(f"[TEST] Result: {result['status']}")

    def show_agents(self):
        """Display all available agents by department."""
        print("\n" + "="*60)
        print("EVE NEXUS - AGENT REGISTRY")
        print("="*60)

        agents_by_dept = self.nexus.dispatcher.agent_pool.list_all_agents()

        for dept, agents in agents_by_dept.items():
            print(f"\n{dept.upper()} FACTORY:")
            for agent in agents:
                print(f"  * {agent['agent_name']:20} - {agent['description']}")

    def show_memory(self):
        """Display memory store contents."""
        print("\n" + "="*60)
        print("EVE NEXUS - MEMORY STORE")
        print("="*60)

        stats = self.nexus.memory.get_stats()
        print(f"\nTotal entries: {stats['total_entries']}")
        print(f"By department: {stats['entries_by_department']}")
        print(f"Most accessed: {stats['most_accessed']}")
        print(f"Average accesses: {stats['average_access_count']:.1f}")

    def show_stats(self):
        """Display system statistics."""
        print("\n" + "="*60)
        print("EVE NEXUS - SYSTEM STATISTICS")
        print("="*60)

        stats = self.nexus.get_stats()
        print(f"\nMemory:")
        print(f"  Entries: {stats['memory']['total_entries']}")
        print(f"  Departments: {list(stats['memory']['entries_by_department'].keys())}")

        print(f"\nEscalations:")
        print(f"  Total: {stats['escalations']['total_escalations']}")
        print(f"  By reason: {stats['escalations']['by_reason']}")

    def show_escalation_dashboard(self):
        """Display the escalation dashboard."""
        self.nexus.show_escalation_dashboard()

    def show_traces(self):
        """Display recorded traces."""
        traces = self.nexus.list_traces()
        print("\n" + "="*60)
        print("EVE NEXUS - RECORDED TRACES")
        print("="*60)
        print(f"\nTotal Traces: {len(traces)}")

        if traces:
            print("\nRecent Traces:")
            for trace_id in traces[-10:]:
                stats = self.nexus.get_trace_stats(trace_id)
                print(f"  [{stats['status']}] {trace_id}: {stats.get('span_count', 0)} spans, " + \
                      f"{stats.get('total_duration_ms', 0):.0f}ms")

    def show_analytics(self):
        """Display the analytics dashboard."""
        self.nexus.show_analytics_dashboard()

    def cleanup(self):
        """Cleanup resources."""
        print("\n[VOICE] Cleaning up...")
        if self.tts:
            self.tts.close()
        print("[VOICE] Goodbye!")


def main():
    """Main entry point for voice orchestrator."""
    import argparse

    parser = argparse.ArgumentParser(description="EVE Nexus Voice Orchestrator")
    parser.add_argument(
        "--mode",
        choices=["interactive", "test", "agents", "memory", "stats", "escalations", "traces", "analytics"],
        default="test",
        help="Mode to run in (default: test)"
    )
    parser.add_argument(
        "--duration",
        type=int,
        default=5,
        help="Listening duration in seconds (default: 5)"
    )
    parser.add_argument(
        "--command",
        type=str,
        help="Text command to process (text mode)"
    )

    args = parser.parse_args()

    orchestrator = VoiceOrchestrator()

    try:
        if args.mode == "interactive":
            orchestrator.interactive_mode(max_iterations=10)
        elif args.mode == "test":
            orchestrator.test_all_departments()
        elif args.mode == "agents":
            orchestrator.show_agents()
        elif args.mode == "memory":
            orchestrator.show_memory()
        elif args.mode == "stats":
            orchestrator.show_stats()
        elif args.mode == "escalations":
            orchestrator.show_escalation_dashboard()
        elif args.mode == "traces":
            orchestrator.show_traces()
        elif args.mode == "analytics":
            orchestrator.show_analytics()
        elif args.command:
            orchestrator.process_text_command(args.command)

    except KeyboardInterrupt:
        print("\n\n[VOICE] Interrupted")
    finally:
        orchestrator.cleanup()


if __name__ == "__main__":
    main()
