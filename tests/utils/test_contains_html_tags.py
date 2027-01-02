"""Case-insensitive HTML tag detection in ``contains_html_tags``.

Covers #1230: ``get_file_type`` routed a local HTML file whose tags are
uppercase or mixed case (e.g. ``<HTML><P>Hello</P></HTML>``) through the
plain-text parser because the detection regex only matched lowercase tag
names. The regex now matches case-insensitively and requires the tag to
end with a delimiter, so generic text like ``List<Pair>`` still does not
match.
"""

import sys
from pathlib import Path

import pytest

_REPO_ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(_REPO_ROOT))

from qwen_agent.utils.utils import contains_html_tags, get_file_type  # noqa: E402


@pytest.fixture
def html_file(tmp_path):
    def _write(html: str) -> str:
        p = tmp_path / "sample.html"
        p.write_text(html, encoding="utf-8")
        return str(p)

    return _write


def test_lowercase_html_is_detected(html_file):
    assert get_file_type(html_file("<html><p>Hello</p></html>")) == "html"


def test_uppercase_html_is_detected(html_file):
    assert get_file_type(html_file("<HTML><P>Hello</P></HTML>")) == "html"


def test_mixed_case_html_is_detected(html_file):
    assert get_file_type(html_file("<Html><Div class='x'>Hi</Div></Html>")) == "html"


def test_plain_text_stays_txt(html_file):
    assert get_file_type(html_file("just some plain words")) == "txt"


def test_tag_names_match_case_insensitively():
    assert contains_html_tags("<P>hello</P>")
    assert contains_html_tags("<SCRIPT src='x'></SCRIPT>")


def test_delimiter_required():
    # 'Pair' starts with a case-insensitive match for 'p' but the tag name
    # is not delimited, so generic generics must not match.
    assert not contains_html_tags("List<Pair>")
    assert not contains_html_tags("<paragraph text>")
    assert not contains_html_tags("<printer on>")


def test_attribute_tags_still_match():
    assert contains_html_tags('<div class="x">y</div>')
    assert contains_html_tags("<li>item</li>")
