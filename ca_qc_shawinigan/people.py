import re
from urllib.parse import unquote

from utils import CanadianPerson as Person
from utils import CanadianScraper

COUNCIL_PAGE = "https://www.shawinigan.ca/ville/conseil-municipal/conseillers-municipaux/"
MAYOR_PAGE = "https://www.shawinigan.ca/ville/conseil-municipal/mot-du-maire/"


class ShawiniganPersonScraper(CanadianScraper):
    def scrape(self):
        page = self.lxmlize(MAYOR_PAGE)
        name = page.xpath('string(//p[./strong[contains(., "maire de Shawinigan")]])').split(",")[0]
        yield self.person(name, "Shawinigan", "Maire", page, [MAYOR_PAGE])

        page = self.lxmlize(COUNCIL_PAGE)
        members = page.xpath('//p[./strong][contains(., "District ")]')
        assert len(members), "No councillors found"

        # Not every member's photo is linked to the district's page, but the sidebar links to all.
        urls = {
            link.text_content()[:11]: link.get("href") for link in page.xpath('//p/a[starts-with(., "District ")]')
        }

        for member in members:
            name = member.xpath("string(./strong)")
            number = re.search(r"District (\d+)", member.text_content()).group(1)
            url = urls[f"District {number}"]
            yield self.person(name, f"District {int(number)}", "Conseiller", self.lxmlize(url), [COUNCIL_PAGE, url])

    def person(self, name, district, role, page, sources):
        p = Person(primary_org="legislature", name=name, district=district, role=role)
        for source in sources:
            p.add_source(source)

        article = page.xpath("//article")[0]

        image = article.xpath('.//img[@class="photo-mots"]/@src')
        if image:
            p.image = image[0]

        contact = article.xpath('.//a[starts-with(@href, "mailto:")]/ancestor::*[self::p or self::div][1]')[0]
        p.add_contact("email", self.get_email(contact))

        phone = self.get_phone(contact, area_codes=[819, 873], error=False)
        if phone:
            p.add_contact("voice", unquote(phone), "legislature")

        return p
