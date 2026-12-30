import re

from utils import CanadianPerson as Person
from utils import CanadianScraper

COUNCIL_PAGE = "https://www.orangeville.ca/en/town-hall/council.aspx"


class OrangevillePersonScraper(CanadianScraper):
    def scrape(self):
        page = self.lxmlize(COUNCIL_PAGE)
        headings = page.xpath(
            '//h3[starts-with(normalize-space(), "Mayor ") or starts-with(normalize-space(), "Deputy Mayor ") or starts-with(normalize-space(), "Councillor ")]'
        )
        assert len(headings) == 7, "Expected 7 council members"

        seat_number = 1
        for heading in headings:
            title = heading.text_content().strip()
            if title.startswith("Mayor "):
                role = "Mayor"
                name = title[len("Mayor ") :]
                district = "Orangeville"
            elif title.startswith("Deputy Mayor "):
                role = "Deputy Mayor"
                name = title[len("Deputy Mayor ") :]
                district = "Orangeville"
            else:
                role = "Councillor"
                name = title[len("Councillor ") :]
                district = f"Orangeville (seat {seat_number})"
                seat_number += 1

            p = Person(primary_org="legislature", name=name, district=district, role=role)
            p.add_source(COUNCIL_PAGE)
            p.image = heading.xpath("./following-sibling::div[1]//img/@src")[0]

            contact = heading.xpath('./following::p[contains(., " by email")][1]')[0]
            p.add_contact("email", self.get_email(contact))
            phone = re.search(r"\d{3}-\d{3}-\d{4}(?: ext\. \d+)?", contact.text_content())
            if phone:
                p.add_contact("voice", phone.group(), "legislature")
            yield p
