# Changelog

Format based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/).

## [0.1.0] - Unreleased

### Added
- Installable `talkgpt` package and command-line interface
- Multi-turn conversation, text mode, provider interfaces and plugins
- Tests, CI, documentation and MIT license
- Streamed replies, spoken sentence by sentence
- "reset" command to clear the conversation memory

### Changed
- Replies come from an open model on a local server (Ollama by default)
- Speech is recognized on your machine with Whisper
- No account, API key or vendor SDK is required
