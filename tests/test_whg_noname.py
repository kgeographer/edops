"""
test_whg_noname.py
------------------
Name-free template lines (profile_templates.md v24): the generator accepts a `<key>.noname` line only beside the line `<key>`
and only without {name}; with no name, fmt and resolve_key use it, and with a name nothing changes. No database or server.
"""
import pytest

from scripts.edop.whg import wo04_fill as W


def test_the_template_has_name_free_lines_beside_every_line_that_uses_a_name():
    text = W.templates()["text"]
    noname = [k for k in text if k.endswith(W.NONAME)]
    assert noname and all(k[: -len(W.NONAME)] in text and "{name}" not in text[k] for k in noname)
    uses_name = [k for k, v in text.items() if "{name}" in v and not k.endswith(W.NONAME)]
    assert all(k + W.NONAME in text for k in uses_name), [k for k in uses_name if k + W.NONAME not in text]


def test_a_name_free_line_with_nothing_to_stand_beside_is_refused():
    text = dict(W.templates()["text"], **{"S9.99.noname": "Nothing to stand beside."})
    with pytest.raises(ValueError, match="no line to stand beside: S9.99.noname"):
        W.check_keys(text)


def test_a_name_free_line_that_uses_a_name_is_refused():
    text = dict(W.templates()["text"])
    text["S1.frame.noname"] += " {name}"
    with pytest.raises(ValueError, match=r"use \{name\}: S1.frame.noname"):
        W.check_keys(text)


def test_fmt_uses_the_name_free_line_only_when_there_is_no_name():
    vals = dict(name="Tbilisi", d=3, river="Kura")
    assert W.fmt("S3.1.named", vals) == "Tbilisi is about 3 km from the Kura."
    with W.nameless():
        assert W.fmt("S3.1.named", vals) == "The place is about 3 km from the Kura."
        assert W.resolve_key("S3.1.named") == "S3.1.named.noname"
        assert W.resolve_key("S1.2a") == "S1.2a"          # a line with no name-free variant is used as it is
    assert W.resolve_key("S3.1.named") == "S3.1.named"
