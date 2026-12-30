# TalkGPT

**An open, modular voice-to-voice AI assistant. Speak, and it answers out loud.**

[![CI](https://github.com/bappy-3/TalkGPT/actions/workflows/ci.yml/badge.svg)](https://github.com/bappy-3/TalkGPT/actions/workflows/ci.yml)
[![License: MIT](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)
![Python 3.9+](https://img.shields.io/badge/python-3.9%2B-blue)

TalkGPT connects speech recognition, a language model and speech synthesis into
a spoken conversation. Each stage sits behind a small interface, so you can swap
the recognizer, the model or the voice without touching the rest.

The goal is a voice assistant you can read, run and reshape: from today's simple
turn-taking loop to streaming, interruptible, fully local speech-to-speech.

> **Project status: alpha.** The turn-based voice loop works. Streaming,
> barge-in and native speech-to-speech are [planned](docs/roadmap.md), not built.

## How it works

```
 microphone ──> speech-to-text ──> language model ──> text-to-speech ──> speaker
                                     ▲       │
                                     └ conversation memory
```

## Features

| Capability | Status |
|---|---|
| Multi-turn spoken conversation with short-term memory | Available |
| Text mode, no audio hardware needed | Available |
| OpenAI and OpenAI-compatible model servers | Available |
| Configurable language, model, voice speed and persona | Available |
| Provider plugins through Python entry points | Available |
| Token and sentence streaming | Planned (interface ready) |
| Interrupting the assistant (barge-in) | Planned (interface ready) |
| Native realtime speech-to-speech | Planned (draft interface) |
| Offline speech recognition and local models | Planned |
| Wake word, tool calling, web UI | Planned |

## Quick start

You need Python 3.9 or newer and an [OpenAI API key](https://platform.openai.com/api-keys)
(or a compatible server).

Voice mode needs PortAudio:

| OS | Command |
|---|---|
| macOS | `brew install portaudio` |
| Debian / Ubuntu | `sudo apt install portaudio19-dev espeak-ng flac` |
| Windows | nothing extra |

```bash
git clone https://github.com/bappy-3/TalkGPT.git
cd TalkGPT
python3 -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -e ".[voice]"
cp .env.example .env             # then add your OPENAI_API_KEY
talkgpt
```

No microphone? Install with `pip install -e .` and run `talkgpt --text`.

## Usage

```bash
talkgpt                      # voice conversation
talkgpt --text               # type and read instead
talkgpt --once               # one question, one answer
talkgpt --language bn-BD     # recognize another language
talkgpt --model MODEL_NAME   # choose the language model
```

Say or type "exit" to finish. All settings are listed in [.env.example](.env.example).

How well a language other than English works depends on the recognizer, the model
and the voices installed on your system.

## Privacy

In voice mode your recorded audio is sent to Google's Web Speech service, and the
transcript and recent history are sent to your model provider. Speech output is
generated on your machine. Do not use it for sensitive conversations. The Google
endpoint used here is meant for development, not production.

## Project layout

```
src/talkgpt/
├── cli.py            # options and wiring
├── pipeline.py       # the conversation loop
├── conversation.py   # history
├── config.py         # settings from the environment
├── registry.py       # provider lookup and plugins
└── providers/        # interfaces and implementations
tests/                # run without network or audio hardware
docs/                 # architecture, providers, roadmap
```

## Contributing

Contributions are welcome. Start with [CONTRIBUTING.md](CONTRIBUTING.md), then
[docs/architecture.md](docs/architecture.md) and [the roadmap](docs/roadmap.md).
Please follow the [Code of Conduct](CODE_OF_CONDUCT.md). Report vulnerabilities
as described in [SECURITY.md](SECURITY.md).

## License

[MIT](LICENSE) © 2023 Al Mustafiz Bappy

TalkGPT is an independent project and is not affiliated with OpenAI.
