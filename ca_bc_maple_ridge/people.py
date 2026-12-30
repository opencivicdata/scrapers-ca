import re

from utils import CanadianPerson as Person
from utils import CanadianScraper

COUNCIL_PAGE = "https://www.mapleridge.ca/your-government/city-council/meet-your-council"


class MapleRidgePersonScraper(CanadianScraper):
    def scrape(self):
        page = self.lxmlize(COUNCIL_PAGE)
        members = page.xpath('//div[contains(@class, "views-row") and contains(@class, "list-item")]')
        assert len(members), "No councillors found"

        seat_number = 0
        for member in members:
            link = member.xpath('.//h3[contains(@class, "list-item__title")]/a')[0]
            role, name = link.text_content().strip().split(" ", 1)
            # Remove post-nominals and parentheticals, like ", KC".
            name = re.split(r",| [(]", name)[0]
            if role == "Mayor":
                district = "Maple Ridge"
            else:
                seat_number += 1
                district = f"Maple Ridge (seat {seat_number})"

            p = Person(primary_org="legislature", name=name, district=district, role=role)
            p.add_source(COUNCIL_PAGE)
            p.add_source(link.attrib["href"])

            image = member.xpath(".//img/@src")
            if image:
                p.image = image[0]

            email = self.get_email(member, error=False)
            if email:
                p.add_contact("email", email)

            phone = self.get_phone(member, area_codes=[604, 778, 236, 672], error=False)
            if phone:
                p.add_contact("voice", phone, "legislature")

            yield p
