# Architecture

## Principles

1. The pipeline depends on interfaces, never on a vendor SDK.
2. The defaults run locally with open models.
3. Optional hardware and packages are imported only when used.
4. Tests run without network, keys or audio devices.

## Components

| Part | Interface | Built-in implementation |
|---|---|---|
| Capture | `AudioSource.record()` | `MicrophoneSource` |
| Recognition | `SpeechToText.transcribe()` | `WhisperSpeechToText` |
| Input turn | `Listener.listen()` | `VoiceListener`, `ConsoleListener` |
| Reply | `LanguageModel.stream_reply()` | `ChatServerModel` |
| Output | `Speaker.speak()` / `stop()` | `SystemSpeaker`, `SilentSpeaker` |

Interfaces are in `src/talkgpt/providers/base.py`. `cli.py` is the only place that
wires concrete classes together.

## One turn

1. The listener returns text, or `None` if nothing usable was heard.
2. `Conversation` builds the system prompt, recent history and the new message.
3. The model yields reply chunks.
4. The reply is recorded and spoken. A failed request leaves history unchanged.

The loop is half-duplex: the microphone is closed while the assistant speaks, so
it does not hear itself.

## Errors

Providers raise `ConfigError` for setup problems and `ProviderError` for runtime
failures. The loop reports a `ProviderError` and carries on.

## Where future work plugs in

- **Streaming:** `stream_reply` already returns an iterator. The built-in provider
  yields one chunk today; the pipeline will need to split chunks into sentences.
- **Barge-in:** `Speaker.stop()` exists. It also needs concurrent capture, voice
  activity detection and echo cancellation.
- **Speech-to-speech:** `providers/realtime.py` drafts an async session. It needs
  its own loop next to `VoiceAssistant`, plus streaming audio input and output.
