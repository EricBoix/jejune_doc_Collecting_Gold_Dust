import re

from pdf_to_markdown import ConverterError
from pdf_to_markdown.typo_rules import TypoRule


class DropCapIsRepaired(TypoRule):
    """Chapters beginnings (that is the first page of a new chapter) start with an
    illumination (decorated first letter) that confuses pypdf. The letter of the
    illumination ends mixed up within the text of the first sentence of the
    chapter: it is put back where it belongs, before the first word of the
    paragraph.

    A rule of this book only: the package has no use of it, hence the rule lives
    in the repository of the book and is brought by its structural information
    (StructuralInfo.book_rules).

    Declaration: the rule in `valid_rules`, and for each chapter, in its
    "chapter_info", the "illumination_delimiter": the letter of the illumination
    followed by the text that stands after it in the extracted text (e.g. "Wwords"
    for a chapter that starts with "W" then "words"), None for a chapter that has
    no illumination.
    Action site: Sanitizer.sanitize_page_text, for each page that opens a chapter.
    Trap: a delimiter that is not found in the text of the page, or found more
    than once, stops the conversion naming the page.
    """

    def repair(
        self,
        page_text: str,
        delimiter: str | None,
        separator_regex: str,
        page_number: int,
    ) -> str:
        """The text of the page that opens a chapter with its illumination put
        back.

        :param delimiter: the illumination_delimiter of the chapter
        :param separator_regex: the regular expression that separates the first
            lines of a chapter (ChapterSplitter.separator_regex)
        """
        if delimiter is None:
            # This chapter has no illumination to fix (probably because there
            # is no illumination at all). Return the original text:
            return page_text

        # The illumination character that got embedded in the text happens to
        # to always be preceded by a return character. Looking for the delimiter
        # prefixed with a return character will make the result a little more
        # secure (yet not foolproof):
        delimiter_with_return = "[\n]" + delimiter
        match = re.search(delimiter_with_return, page_text)
        if not match:
            raise ConverterError(
                f"DropCapIsRepaired: the delimiter {delimiter!r} of the "
                f"illumination is not found in the text of the page "
                f"{page_number + 1} (index {page_number}), which starts with "
                f"{page_text[:100]!r}."
            )
        if len(re.findall(delimiter_with_return, page_text)) > 1:
            raise ConverterError(
                f"DropCapIsRepaired: the delimiter {delimiter!r} of the "
                f"illumination is found more than once in the text of the page "
                f"{page_number + 1} (index {page_number})."
            )

        # We shall only "fix" on the illumination concerned part of the text,
        # that is the text appearing before the delimiter. We thus split the
        # text in two parts:
        # - illumination_part: the part of the text that is prior to the
        #   delimiter and on which we shall proceed with modifications
        # - end_of_text: the remaining of the text that shall remain unchanged.
        illumination_part = page_text[: match.end()]
        end_of_text = page_text[match.end() :]

        # The first thing to do is to remove the illumination character from
        # the text. We use this opportunity to replace the return character,
        # that prefixed the delimiter, with a whitespace:
        corrected_snippet = delimiter[1:]
        illumination_part = re.sub(
            delimiter_with_return, " " + corrected_snippet, illumination_part
        )
        # The second thing to do is to reinsert the illumination character
        # within the text. It belongs right before the first word of the
        # paragraph, that is the first indented line. Note that this is not
        # always the very beginning of the text: some chapters have a title
        # line (e.g. "CAUSE AND EFFECT CHAIN") standing prior to the paragraph.
        paragraph_start = re.search(r"^ +(?=\S)", illumination_part, re.MULTILINE)
        if paragraph_start:
            # The hand made indentation is dropped (it would be overwritten
            # by the illumination drawing of the leading character)
            title_part = illumination_part[: paragraph_start.start()]
            paragraph_part = illumination_part[paragraph_start.end() :]
        else:
            title_part = ""
            paragraph_part = illumination_part
        # Eventually remove the occurrence (or the couple occurrences) of
        # returns + whitespaces that were added to reserve some space for the
        # illuminations on the second or third line of the text. Only the
        # paragraph is concerned (the title, if any, must keep its own line).
        # The following does work but goes too far...
        paragraph_part = re.sub("(\n( *))", " ", paragraph_part)
        # When the illumination character is a word on its own (e.g. "A
        # remember") it must be separated from the first word of the paragraph
        illumination_character = delimiter[0]
        if corrected_snippet[:1].isspace():
            illumination_character += " "
        illumination_part = title_part + illumination_character + paragraph_part
        # The third fix consists in removing the hand made spacing of the
        # beginning of the text (that would be overwritten by the illumination
        # drawing of the leading character):
        illumination_part = re.sub(
            separator_regex + "( *)",
            "",
            illumination_part,
        )

        # Eventually update the text of the page
        return illumination_part + end_of_text
