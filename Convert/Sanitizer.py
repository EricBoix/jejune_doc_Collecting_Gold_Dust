class Sanitizer:
    """Sanitizer for Collecting Gold Dust book."""

    def __init__(self, structural_info):
        self.structural_info = structural_info
        self.chapter_splitter = structural_info.get_chapter_splitter()

    def sanitize_page_text(self, extracted_page):
        """
        After extraction of the text from the original pdf, some ad hoc
        manual cleaning is alas required. The header of the page is removed
        beforehand by the rule RunningHeaderIsRemovedByPattern, from the pattern
        that StructuralInfo.get_page_header declares.
        """
        # Rule DropCapIsRepaired (a rule of this book, see DropCapIsRepaired.py)
        drop_cap_rule = self.structural_info.rule_if_holds("DropCapIsRepaired")
        if drop_cap_rule is not None and self.chapter_splitter.holds_new_chapter(
            extracted_page
        ):
            page_number = extracted_page.page_number
            extracted_page.text = drop_cap_rule.repair(
                extracted_page.text,
                self.structural_info._get_chapter_info(page_number)[
                    "illumination_delimiter"
                ],
                self.chapter_splitter.separator_regex,
                page_number,
            )
