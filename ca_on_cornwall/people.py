import re

from utils import CanadianPerson as Person
from utils import CanadianScraper

COUNCIL_PAGE = "https://www.cornwall.ca/en/government-council/council-and-committees/"


class CornwallPersonScraper(CanadianScraper):
    def scrape(self):
        page = self.lxmlize(COUNCIL_PAGE)

        # The mayor's contact details are in the item after the biography.
        mayor = page.xpath('//div[contains(@class, "item ")][.//h2[normalize-space()="Mayor"]]')
        assert len(mayor), "No mayor found"
        biography = mayor[0].xpath('normalize-space(.//p[starts-with(normalize-space(), "Mayor ")])')
        name = re.search(r"Mayor (.+?) (?:was|is|has)\b", biography).group(1)
        yield self.make_person(mayor[0].getnext(), name, "Mayor", "Cornwall")

        councillors = page.xpath(
            '//div[contains(@class, "item ")][.//h3[starts-with(normalize-space(), "Councillor ")]]'
        )
        assert len(councillors), "No councillors found"
        for seat_number, councillor in enumerate(councillors, 1):
            role, name = councillor.xpath("normalize-space(.//h3)").split(" ", 1)
            yield self.make_person(councillor, name, role, f"Cornwall (seat {seat_number})")

    def make_person(self, member, name, role, district):
        p = Person(primary_org="legislature", name=name, district=district, role=role)
        p.add_source(COUNCIL_PAGE)

        # The placeholder image is the city's logo.
        image = member.xpath('.//img[not(contains(@src, "logo"))]/@src')
        if image:
            p.image = image[0]

        email = self.get_email(member, error=False)
        if email:
            p.add_contact("email", email)

        phone = self.get_phone(member, area_codes=[613, 343], error=False)
        if phone:
            p.add_contact("cell", phone, "legislature")

        return p
