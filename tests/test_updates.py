import io
import json
import urllib.request

import pytest

from pureplay import updates


@pytest.fixture
def answer(monkeypatch):
    def set_answer(text):
        monkeypatch.setattr(urllib.request, "urlopen",
                            lambda request, timeout: io.BytesIO(text.encode()))
    return set_answer


@pytest.mark.parametrize("tag, current, expected", [
    ("v2.1.0", "2.0.0", "2.1.0"),
    ("v2.0.10", "2.0.9", "2.0.10"),
    ("v2.0.0", "2.0.0.dev3", "2.0.0"),
    ("v2.0", "2.0.0", None),
    ("v1.0", "2.0.0.dev3", None),
    ("algo raro", "2.0.0", None),
])
def test_tells_only_about_later_versions(answer, tag, current, expected):
    answer(json.dumps({"tag_name": tag}))
    assert updates.newer_version(current) == expected


@pytest.mark.parametrize("text", ["", "<html>", "[]", "{}", '{"tag_name": null}'])
def test_a_strange_answer_is_ignored(answer, text):
    answer(text)
    assert updates.newer_version("1.0") is None


def test_no_connection_is_not_an_error(monkeypatch):
    def fail(request, timeout):
        raise OSError("sin red")

    monkeypatch.setattr(urllib.request, "urlopen", fail)
    assert updates.newer_version("1.0") is None
