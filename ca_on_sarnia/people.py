import re

from utils import CanadianPerson as Person
from utils import CanadianScraper

COUNCIL_PAGE = "https://www.sarnia.ca/mayor-and-city-council/"


class SarniaPersonScraper(CanadianScraper):
    def scrape(self):
        page = self.lxmlize(COUNCIL_PAGE)

        mayor = page.xpath('//h3[starts-with(normalize-space(), "Mayor ")]')
        assert len(mayor), "No mayor found"
        name = mayor[0].text_content().strip().removeprefix("Mayor ")
        yield self.make_person(mayor[0], name, "Mayor", "Sarnia")

        # Titles are like "First Last – City-County Councillor".
        councillors = page.xpath('//p[strong[contains(., " Councillor")]]')
        assert len(councillors), "No councillors found"
        for seat_number, councillor in enumerate(councillors, 1):
            name = re.split(r"\s+[–-]\s+", councillor.text_content().strip())[0]
            yield self.make_person(councillor, name, "Councillor", f"Sarnia (seat {seat_number})")

    def make_person(self, heading, name, role, district):
        details = heading.getnext()

        p = Person(primary_org="legislature", name=name, district=district, role=role)
        p.add_source(COUNCIL_PAGE)

        image = details.xpath(".//img/@src")
        if image:
            p.image = image[0]

        email = self.get_email(details, error=False)
        if email:
            p.add_contact("email", email)

        phone = self.get_phone(details, area_codes=[226, 519, 548], error=False)
        if phone:
            p.add_contact("voice", phone, "legislature")

        return p
