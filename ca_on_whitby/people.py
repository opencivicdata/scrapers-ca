import re

from utils import CanadianPerson as Person
from utils import CanadianScraper

COUNCIL_PAGE = "https://www.whitby.ca/town-hall/mayor-and-council/"


class WhitbyPersonScraper(CanadianScraper):
    def scrape(self):
        page = self.lxmlize(COUNCIL_PAGE)

        councillors = page.xpath('//a[contains(@href, "#collapse_")][contains(., ", ")][contains(., " Councillor")]')
        assert len(councillors), "No councillors found"

        # The other accordions under the mayor's have headings like "Mayor's Community Update".
        mayor = page.xpath('//a[contains(@href, "#collapse_")][starts-with(normalize-space(), "Mayor ")]')[0]
        for link in [mayor, *councillors]:
            title = " ".join(link.text_content().split())
            match = re.search(r"^(.+), (\w+ Ward) (Regional|Town) Councillor$", title)
            if match:
                name, district = match.group(1, 2)
                role = "Regional Councillor" if match.group(3) == "Regional" else "Councillor"
            else:
                name, district, role = title.removeprefix("Mayor "), "Whitby", "Mayor"

            p = Person(primary_org="legislature", name=name, district=district, role=role)
            p.add_source(COUNCIL_PAGE)

            content = page.get_element_by_id(link.attrib["aria-controls"])
            phone = self.get_phone(content, error=False)
            if phone:
                p.add_contact("voice", phone, "legislature")
            email = self.get_email(content, error=False)
            if email:
                p.add_contact("email", email)
            image = content.xpath(".//img/@src")
            if image:
                p.image = image[0]
            yield p
