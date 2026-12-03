"""The rule DropCapIsRepaired puts the illuminated initial of a chapter back."""

import pytest

from pdf_to_markdown import ConverterError

from DropCapIsRepaired import DropCapIsRepaired

RULE = DropCapIsRepaired()
# The pattern that separates the first lines of a chapter in the text of its page
SEPARATOR_REGEX = r"\n\n"
# The text that pypdf extracts from a chapter starting with the initial "W" then
# "words": the initial ends alone on a line, within the first sentence
PAGE_TEXT = (
    "   hen I began to meditate,\nWwords came to me slowly. And the text goes on."
)


class TestRepair:
    def test_the_initial_is_put_back_before_the_first_word(self):
        repaired = RULE.repair("   When I began\nWwords", "Wwords", SEPARATOR_REGEX, 20)
        assert "Wwords" not in repaired
        assert repaired.startswith("W")

    def test_a_chapter_without_illumination_is_left_as_it_is(self):
        assert RULE.repair(PAGE_TEXT, None, SEPARATOR_REGEX, 20) == PAGE_TEXT

    def test_the_text_after_the_delimiter_is_left_as_it_is(self):
        repaired = RULE.repair(PAGE_TEXT, "Wwords", SEPARATOR_REGEX, 20)
        assert repaired.endswith(" came to me slowly. And the text goes on.")


class TestTrap:
    def test_a_delimiter_that_is_not_found_stops_the_conversion_naming_the_page(self):
        with pytest.raises(ConverterError, match=r"page 21 \(index 20\)"):
            RULE.repair(PAGE_TEXT, "Zzzz", SEPARATOR_REGEX, 20)

    def test_a_delimiter_found_more_than_once_stops_the_conversion(self):
        twice = "   hen I began\nWwords came,\nWwords again."
        with pytest.raises(ConverterError, match="more than once"):
            RULE.repair(twice, "Wwords", SEPARATOR_REGEX, 20)
