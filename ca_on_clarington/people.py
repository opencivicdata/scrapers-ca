import re

from utils import CanadianPerson as Person
from utils import CanadianScraper

COUNCIL_PAGE = "https://www.clarington.net/town-hall/mayor-and-council/"


class ClaringtonPersonScraper(CanadianScraper):
    def scrape(self):
        page = self.lxmlize(COUNCIL_PAGE)

        section = page.xpath('//div[./h2[normalize-space() = "Meet the Mayor"]][.//img]')[0]
        image = section.xpath('.//img[starts-with(@alt, "Mayor ")]')[0]
        name = image.attrib["alt"].removeprefix("Mayor ")
        p = Person(
            primary_org="legislature", name=name, district="Clarington", role="Mayor", image=image.attrib["src"]
        )
        p.add_source(COUNCIL_PAGE)
        p.add_contact("email", self.get_email(page, '//li[contains(., "Email the Mayor")]'))
        yield p

        councillors = page.xpath('//a[contains(@href, "#collapse_")][contains(., "Councillor Ward")]')
        assert len(councillors), "No councillors found"

        for link in councillors:
            title = " ".join(link.text_content().split())
            name, role, district = re.search(r"^(.+) [-–] ((?:Regional )?Councillor) (Wards? .+)$", title).groups()

            p = Person(primary_org="legislature", name=name, district=district, role=role)
            p.add_source(COUNCIL_PAGE)

            content = page.get_element_by_id(link.attrib["aria-controls"])
            email = self.get_email(content, error=False)
            if email:
                p.add_contact("email", email)
            image = content.xpath(".//img/@src")
            if image:
                p.image = image[0]
            yield p
