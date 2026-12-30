"""Groups streamed text into sentences, so speech can start early."""

import re
from collections.abc import Iterable, Iterator

# Western and Bengali/Hindi marks need a following space, which keeps "3.14" whole.
# Chinese and Japanese marks do not. A newline always ends a sentence.
_END = re.compile(r"""[.!?…।]+["')\]”’]*(?=\s)|[。！？]+[」』”’]*|\n""")


def split_sentences(chunks: Iterable[str]) -> Iterator[str]:
    """Yield each sentence as soon as the chunks received so far complete it."""
    buffer = ""
    for chunk in chunks:
        buffer += chunk
        while match := _END.search(buffer):
            sentence, buffer = buffer[: match.end()].strip(), buffer[match.end() :]
            if sentence:
                yield sentence
    if buffer.strip():
        yield buffer.strip()
