from utils import CanadianPerson as Person
from utils import CanadianScraper

COUNCIL_PAGE = "https://www.canmore.ca/your-government/council/your-council"


class CanmorePersonScraper(CanadianScraper):
    def scrape(self):
        page = self.lxmlize(COUNCIL_PAGE)
        members = page.xpath(
            '//div[contains(@class, "type--accordion-article")]'
            '[.//button[starts-with(normalize-space(), "Mayor ") or starts-with(normalize-space(), "Councillor ")]]'
        )
        assert len(members), "No councillors found"

        seat_number = 0
        for member in members:
            role, name = member.xpath("normalize-space(.//button)").split(" ", 1)
            if role == "Mayor":
                district = "Canmore"
            else:
                seat_number += 1
                district = f"Canmore (seat {seat_number})"

            p = Person(primary_org="legislature", name=name, district=district, role=role)
            p.add_source(COUNCIL_PAGE)

            image = member.xpath(".//figure//img/@src")
            if image:
                p.image = image[0]

            email = self.get_email(member, error=False)
            if email:
                p.add_contact("email", email)

            for label, contact_type in (("Office", "voice"), ("Cell", "cell"), ("Fax", "fax")):
                number = member.xpath(f'.//p[starts-with(normalize-space(), "{label}:")]')
                if number:
                    p.add_contact(contact_type, self.get_phone(number[0], area_codes=[403, 587]), "legislature")

            yield p
