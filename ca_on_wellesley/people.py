import re

from utils import CanadianPerson as Person
from utils import CanadianScraper

COUNCIL_PAGE = "https://www.wellesley.ca/council-and-administration/council/"
WARDS = {"Ward One": "Ward 1", "Ward Two": "Ward 2", "Ward Three": "Ward 3", "Ward Four": "Ward 4"}


class WellesleyPersonScraper(CanadianScraper):
    def scrape(self):
        page = self.lxmlize(COUNCIL_PAGE)

        # The wards' elements are nested in each other, so match each person's sentence.
        members = page.xpath(
            '//div[contains(@id, "collapse_")]//text()[contains(., " is serving ")][contains(., "Mayor ") or contains(., "Councillor ")]'
        )
        assert len(members), "No councillors found"

        for member in members:
            role, name, district = re.search(r"(Mayor|Councillor) (.+?) is serving .+ for (.+)\.", member).groups()

            p = Person(primary_org="legislature", name=name, district=WARDS.get(district, "Wellesley"), role=role)
            p.add_source(COUNCIL_PAGE)

            email_node, phone_node = member.getparent().xpath("(./p | ./following::p)[position() <= 2]")
            email = self.get_email(email_node, error=False)
            if email:
                p.add_contact("email", email)
            phone = self.get_phone(phone_node, error=False)
            if phone:
                p.add_contact("voice", phone, "legislature")
            yield p
