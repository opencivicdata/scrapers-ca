import re

from utils import CanadianPerson as Person
from utils import CanadianScraper

COUNCIL_PAGE = "https://www.countygp.ab.ca/council-administration/council/"


class GrandePrairieCountyNo1PersonScraper(CanadianScraper):
    def scrape(self):
        page = self.lxmlize(COUNCIL_PAGE)

        headings = page.xpath('//*[self::h2 or self::h3][starts-with(normalize-space(), "Division ")]')
        assert len(headings), "No councillors found"
        for heading in headings:
            info = heading.getparent()
            link = info.xpath('.//a[contains(@href, "mailto:")]')[0]
            name = re.search(r"(?:Reeve|Councillor) (.+)", link.text_content()).group(1)

            p = Person(primary_org="legislature", name=name, district=heading.text_content(), role="Councillor")
            p.add_source(COUNCIL_PAGE)
            p.image = heading.xpath("./ancestor::section[1]//img/@src")[0]
            p.add_contact("email", self.get_email(info))
            p.add_contact("cell", self.get_phone(info, area_codes=[780, 587]), "legislature")
            yield p
