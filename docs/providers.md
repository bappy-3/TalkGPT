# Adding a provider

Implement one interface from `talkgpt.providers.base` and write a factory that
takes `Settings`.

```python
from talkgpt.providers.base import Speaker


class MySpeaker(Speaker):
    def speak(self, text: str) -> None:
        ...


def create(settings):
    return MySpeaker()
```

**As a separate package**, declare an entry point. The groups are `talkgpt.stt`,
`talkgpt.llm` and `talkgpt.tts`.

```toml
[project.entry-points."talkgpt.tts"]
myvoice = "talkgpt_myvoice:create"
```

Install it next to TalkGPT and set `TALKGPT_TTS=myvoice`.

**As a built-in**, add the module under `src/talkgpt/providers/`, register it in
`registry.py`, put new dependencies in an optional extra, and add tests that use
a fake client.
