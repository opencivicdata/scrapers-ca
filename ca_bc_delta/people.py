from utils import CanadianPerson as Person
from utils import CanadianScraper

COUNCIL_PAGE = "https://www.delta.ca/city-hall/delta-council/delta-council-members"


class DeltaPersonScraper(CanadianScraper):
    def scrape(self):
        page = self.lxmlize(COUNCIL_PAGE)
        members = page.xpath(
            '//div[contains(concat(" ", normalize-space(@class), " "), " m-accordion ")]'
            '[.//button[starts-with(normalize-space(), "Mayor ") or starts-with(normalize-space(), "Councillor ")]]'
        )
        assert len(members), "No councillors found"

        seat_number = 0
        for member in members:
            role, name = member.xpath("normalize-space(.//button)").split(" ", 1)
            if role == "Mayor":
                district = "Delta"
            else:
                seat_number += 1
                district = f"Delta (seat {seat_number})"

            p = Person(primary_org="legislature", name=name, district=district, role=role)
            p.add_source(COUNCIL_PAGE)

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
