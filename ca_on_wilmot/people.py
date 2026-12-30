import re

from utils import CanadianPerson as Person
from utils import CanadianScraper

COUNCIL_PAGE = "https://www.wilmot.ca/township-office/council/"


class WilmotPersonScraper(CanadianScraper):
    def scrape(self):
        page = self.lxmlize(COUNCIL_PAGE)

        councillors = page.xpath(
            '//a[contains(@href, "#collapse_")][contains(., "Mayor ") or contains(., " Councillor ")]'
        )
        assert len(councillors), "No councillors found"

        seat_number = 0
        for link in councillors:
            title = " ".join(link.text_content().split())
            district, role, name = re.search(r"^(?:(Ward \d+) )?(Mayor|Councillor) (.+)$", title).groups()
            if role == "Mayor":
                district = "Wilmot"
            elif district == "Ward 4":
                seat_number += 1
                district = f"{district} (seat {seat_number})"

            p = Person(primary_org="legislature", name=name, district=district, role=role)
            p.add_source(COUNCIL_PAGE)

            content = page.get_element_by_id(link.attrib["aria-controls"])
            phone = self.get_phone(content, error=False)
            if phone:
                p.add_contact("voice", phone, "legislature")
            email = self.get_email(content, error=False)
            if email:
                p.add_contact("email", email)
            yield p
