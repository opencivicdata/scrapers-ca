import re

from utils import CanadianPerson as Person
from utils import CanadianScraper

COUNCIL_PAGE = "https://www.stratford.ca/inside-city-hall/city-council/city-council-contact/"


class StratfordPersonScraper(CanadianScraper):
    def scrape(self):
        page = self.lxmlize(COUNCIL_PAGE)
        members = page.xpath(
            '//div[contains(concat(" ", normalize-space(@class), " "), " item ")]'
            '[.//p[starts-with(normalize-space(), "Mayor ") or starts-with(normalize-space(), "Councillor ")]]'
        )
        assert len(members), "No council members found"

        seat_number = 1
        for member in members:
            role, name = member.xpath('normalize-space(.//p[contains(@class, "heading")])').split(" ", 1)
            if role == "Mayor":
                district = "Stratford"
            else:
                district = f"Stratford (seat {seat_number})"
                seat_number += 1

            p = Person(primary_org="legislature", name=name, district=district, role=role)
            p.add_source(COUNCIL_PAGE)

            image = member.xpath(".//img/@src")
            if image:
                p.image = image[0]

            email = self.get_email(member, error=False)
            if email:
                p.add_contact("email", email)

            # Without an extension, the number is city hall's.
            phone = re.search(r"([\d-]{12}) extension (\d+)", member.text_content())
            if phone:
                p.add_contact("voice", " x".join(phone.groups()), "legislature")

            yield p
