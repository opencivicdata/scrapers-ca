import re

from utils import CanadianPerson as Person
from utils import CanadianScraper

COUNCIL_PAGE = "https://www.grimsby.ca/town-hall/mayor-and-council/"


class GrimsbyPersonScraper(CanadianScraper):
    def scrape(self):
        page = self.lxmlize(COUNCIL_PAGE)

        heading = page.xpath('//h3[normalize-space() = "About the Mayor"]')[0]
        bio = heading.xpath("normalize-space(./following-sibling::p[1])")
        name = re.search(r"^Mayor (.+?) is ", bio).group(1)
        contact = heading.xpath('./following-sibling::p[contains(., "Contact the Mayor")]')[0]
        yield self.make_person(name, "Mayor", "Grimsby", heading, contact)

        wards = page.xpath('//a[contains(@href, "#collapse_")][starts-with(normalize-space(), "Ward ")]')
        assert len(wards), "No councillors found"

        for ward in wards:
            ward_name = ward.xpath("normalize-space()")
            content = page.get_element_by_id(ward.attrib["aria-controls"])
            headings = content.xpath('.//h3[starts-with(normalize-space(), "Councillor ")]')
            for seat_number, heading in enumerate(headings, 1):
                name = heading.xpath("normalize-space()").removeprefix("Councillor ")
                contact = heading.xpath('./following-sibling::*[contains(., "Phone:")][1]')[0]
                yield self.make_person(name, "Councillor", f"{ward_name} (seat {seat_number})", heading, contact)

    def make_person(self, name, role, district, heading, contact):
        p = Person(primary_org="legislature", name=name, district=district, role=role)
        p.add_source(COUNCIL_PAGE)
        image = heading.xpath('./following-sibling::div[contains(@class, "image")][1]//img/@src')
        if image:
            p.image = image[0]
        phone = self.get_phone(contact, error=False)
        if phone:
            p.add_contact("voice", phone, "legislature")
        email = self.get_email(contact, error=False)
        if email:
            p.add_contact("email", email)
        return p
