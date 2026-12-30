import pytest

from talkgpt.sentences import split_sentences


@pytest.mark.parametrize(
    "chunks, expected",
    [
        (["Hi the", "re. How are", " you?"], ["Hi there.", "How are you?"]),
        (["Pi is 3.", "14 today."], ["Pi is 3.14 today."]),
        (["Wait..", ". what?! ", "Ok"], ["Wait...", "what?!", "Ok"]),
        (['He said "no." Then left.'], ['He said "no."', "Then left."]),
        (["你好。再见。"], ["你好。", "再见。"]),
        (["আমি ভালো। তুমি?"], ["আমি ভালো।", "তুমি?"]),
        (["one\n\ntwo"], ["one", "two"]),
        (["", "  "], []),
    ],
)
def test_split_sentences(chunks, expected):
    assert list(split_sentences(chunks)) == expected


def test_yields_before_the_stream_ends():
    def chunks():
        yield "First. "
        raise AssertionError("read too far")

    assert next(split_sentences(chunks())) == "First."
