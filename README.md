# TalkGPT

**An open-source voice-to-voice AI that runs on your own machine. Speak, and it answers out loud.**

[![CI](https://github.com/bappy-3/TalkGPT/actions/workflows/ci.yml/badge.svg)](https://github.com/bappy-3/TalkGPT/actions/workflows/ci.yml)
[![License: MIT](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)
![Python 3.9+](https://img.shields.io/badge/python-3.9%2B-blue)

TalkGPT connects speech recognition, an open language model and speech synthesis
into a spoken conversation. No account or API key is needed. Each stage sits
behind a small interface, so you can swap the recognizer, the model or the voice
without touching the rest.

The goal is a voice assistant you can read, run and reshape: from today's simple
turn-taking loop to streaming, interruptible speech-to-speech.

> **Project status: alpha.** The turn-based voice loop works.
> Barge-in and native speech-to-speech are [planned](docs/roadmap.md), not built.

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
| Offline speech recognition with Whisper | Available |
| Open models through Ollama, llama.cpp, vLLM and similar | Available |
| Configurable language, model, voice speed and persona | Available |
| Provider plugins through Python entry points | Available |
| Streamed replies, spoken sentence by sentence | Available |
| Interrupting the assistant (barge-in) | Planned (interface ready) |
| Native realtime speech-to-speech | Planned (draft interface) |
| Open-source neural voices | Planned |
| Wake word, tool calling, web UI | Planned |

## Quick start

You need Python 3.9 or newer and a model server. The default is
[Ollama](https://ollama.com): install it, then download a model.

```bash
ollama pull llama3.2
```

Voice mode needs PortAudio:

| OS | Command |
|---|---|
| macOS | `brew install portaudio` |
| Debian / Ubuntu | `sudo apt install portaudio19-dev espeak-ng` |
| Windows | nothing extra |

```bash
git clone https://github.com/bappy-3/TalkGPT.git
cd TalkGPT
python3 -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -e ".[voice]"
talkgpt
```

If pip tries to compile `av` and fails, which can happen on older systems, run
`pip install --prefer-binary -e ".[voice]"`.

No microphone? Install with `pip install -e .` and run `talkgpt --text`.

## Usage

```bash
talkgpt                      # voice conversation
talkgpt --text               # type and read instead
talkgpt --once               # one question, one answer
talkgpt --language bn-BD     # recognize another language
talkgpt --model MODEL_NAME   # choose the language model
```

Say or type "exit" to finish, or "reset" to clear the conversation memory. All settings are listed in [.env.example](.env.example); copy it to `.env` to change them.

How well a language other than English works depends on the recognizer, the model
and the voices installed on your system.

## Privacy

With the default settings, speech recognition, the model and speech output all run
on your machine. The network is used to download models the first time. If you
point `TALKGPT_BASE_URL` at a remote server, your transcripts and recent history
are sent there.

Model weights have their own licenses. Check the license of the model you choose.
Voices come from your operating system, and on macOS and Windows they are not
open source.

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
