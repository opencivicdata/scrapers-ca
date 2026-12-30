import re

from utils import CanadianPerson as Person
from utils import CanadianScraper

COUNCIL_PAGE = "https://www.ville.kirkland.qc.ca/portrait-municipal/conseil-municipal/elus-municipaux"


class KirklandPersonScraper(CanadianScraper):
    def scrape(self):
        page = self.lxmlize(COUNCIL_PAGE)

        councillors = page.xpath('//td[.//h2[normalize-space() = "Maire" or starts-with(., "District ")]]')
        assert len(councillors), "No councillors found"
        for councillor in councillors:
            heading = councillor.xpath("normalize-space(.//h2)")
            name = councillor.xpath("normalize-space(.//strong)")
            if not name or "vacant" in name.lower():
                continue

            if heading.startswith("Maire"):
                role = "Maire"
                district = "Kirkland"
            else:
                role = "Conseiller"
                district = re.search(r"District \d+", heading).group(0)

            phone = re.search(r"(514 \d{3}-\d{4})\W+(\d+)", councillor.text_content())

            p = Person(primary_org="legislature", name=name, district=district, role=role)
            p.add_source(COUNCIL_PAGE)
            p.add_contact("voice", f"{phone.group(1)} x{phone.group(2)}", "legislature")
            p.add_contact("email", self.get_email(councillor))
            image = councillor.xpath(".//img/@src")
            if image:
                p.image = image[0]
            yield p
