# Contributing

Thanks for helping. Bug fixes, providers, docs and tests are all welcome.

## Setup

```bash
git clone https://github.com/<your-username>/TalkGPT.git
cd TalkGPT
python3 -m venv .venv && source .venv/bin/activate
pip install -e ".[dev]"          # add ,voice to work on audio
```

## Before opening a pull request

```bash
ruff check .
ruff format --check .
pytest
```

- Branch from `main` and keep one topic per pull request.
- Add or update tests. They must not need network, API keys or a microphone.
- Never commit keys, `.env` files or voice recordings.
- Update the docs and `CHANGELOG.md` when behavior changes.

For large changes, such as anything on the [roadmap](docs/roadmap.md), open an
issue first. To add a speech or model backend, see [docs/providers.md](docs/providers.md).

By contributing, you agree that your work is released under the MIT License.
