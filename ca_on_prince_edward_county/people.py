import re
from collections import defaultdict

from utils import CanadianPerson as Person
from utils import CanadianScraper

COUNCIL_PAGE = "https://www.thecounty.ca/government/council/"
MULTIPLE_SEAT_WARDS = {"Picton", "Bloomfield/Hallowell", "Ameliasburgh"}


class PrinceEdwardCountyPersonScraper(CanadianScraper):
    def scrape(self):
        page = self.lxmlize(COUNCIL_PAGE)

        mayor = page.xpath(
            '//img[contains(@alt, "photo of Mayor")]/ancestor::div[.//h2][.//a[contains(@href, "mailto:")]][1]'
        )
        assert len(mayor), "No mayor found"
        p = self.make_person(mayor[0], mayor[0].xpath("normalize-space(.//h2)"), "Mayor", "Prince Edward County")
        for label, contact_type in (("Phone", "voice"), ("Cell", "cell")):
            phone = mayor[0].xpath("string(.//p[normalize-space()=$label]/following::p[1])", label=label)
            if phone:
                p.add_contact(contact_type, phone, "legislature")
        yield p

        councillors = page.xpath('//p[starts-with(normalize-space(), "Ward ")]/ancestor::div[.//h3][1]')
        assert len(councillors), "No councillors found"

        seat_numbers = defaultdict(int)
        for councillor in councillors:
            ward = councillor.xpath('normalize-space(.//p[starts-with(normalize-space(), "Ward ")])')
            district = re.split(r" [–-] ", ward, maxsplit=1)[1]
            if district in MULTIPLE_SEAT_WARDS:
                seat_numbers[district] += 1
                district = f"{district} (seat {seat_numbers[district]})"

            p = self.make_person(councillor, councillor.xpath("normalize-space(.//h3)"), "Councillor", district)
            phone = self.get_phone(councillor, error=False)
            if phone:
                p.add_contact("cell", phone, "legislature")
            yield p

    def make_person(self, member, name, role, district):
        p = Person(primary_org="legislature", name=name, district=district, role=role)
        p.add_source(COUNCIL_PAGE)

        image = member.xpath(".//img/@src")
        if image:
            p.image = image[0]

        email = self.get_email(member, error=False)
        if email:
            p.add_contact("email", email)

        return p
