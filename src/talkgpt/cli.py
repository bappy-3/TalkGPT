"""Command-line entry point: parses options and wires providers together."""

import argparse
import sys
from collections.abc import Sequence
from dataclasses import replace
from typing import Optional

from talkgpt import __version__, registry
from talkgpt.config import Settings
from talkgpt.conversation import Conversation
from talkgpt.errors import TalkGPTError
from talkgpt.pipeline import VoiceAssistant


def _parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="talkgpt", description="Talk to an AI model.")
    parser.add_argument("--text", action="store_true", help="type instead of using audio")
    parser.add_argument("--once", action="store_true", help="answer one utterance, then exit")
    parser.add_argument("--model", help="language model name")
    parser.add_argument("--language", help="speech recognition language, e.g. en-US or bn-BD")
    parser.add_argument("--version", action="version", version=f"%(prog)s {__version__}")
    return parser


def build_assistant(settings: Settings, text_mode: bool) -> VoiceAssistant:
    model = registry.create("llm", settings.llm, settings)
    if text_mode:
        from talkgpt.providers.console import ConsoleListener, SilentSpeaker

        listener, speaker = ConsoleListener(), SilentSpeaker()
    else:
        from talkgpt.providers.voice import MicrophoneSource, VoiceListener

        source = MicrophoneSource(settings.listen_timeout, settings.phrase_time_limit)
        listener = VoiceListener(source, registry.create("stt", settings.stt, settings))
        speaker = registry.create("tts", settings.tts, settings)
    conversation = Conversation(settings.system_prompt, settings.max_history_turns)
    return VoiceAssistant(listener, model, speaker, conversation)


def _load_dotenv() -> None:
    from dotenv import find_dotenv, load_dotenv

    load_dotenv(find_dotenv(usecwd=True))


def main(argv: Optional[Sequence[str]] = None) -> int:
    args = _parser().parse_args(argv)
    try:
        _load_dotenv()
        settings = Settings.from_env()
        overrides = {"model": args.model, "language": args.language}
        settings = replace(settings, **{k: v for k, v in overrides.items() if v})
        assistant = build_assistant(settings, args.text)
        print('Say or type "exit" to quit, or "reset" to start over.')
        assistant.run(once=args.once)
    except TalkGPTError as error:
        print(f"Error: {error}", file=sys.stderr)
        return 1
    except KeyboardInterrupt:
        print()
    return 0
