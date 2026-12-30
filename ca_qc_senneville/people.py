import re

from utils import CanadianPerson as Person
from utils import CanadianScraper

COUNCIL_PAGE = "https://www.senneville.ca/municipalite/vie-democratique/conseil-municipal/"


class SennevillePersonScraper(CanadianScraper):
    def scrape(self):
        page = self.lxmlize(COUNCIL_PAGE)

        councillors = page.xpath('//div[contains(@class, "wp-block-media-text ")][.//h2]')
        assert len(councillors), "No councillors found"
        for councillor in councillors:
            role_and_district, name = councillor.xpath("normalize-space(.//h2)").split(" – ")
            if "Vacant" in name:
                continue
            if "Maire" in role_and_district:
                role = "Maire"
                district = "Senneville"
            else:
                role = "Conseiller"
                district = re.search(r"District \d+", role_and_district).group(0)

            p = Person(primary_org="legislature", name=name, district=district, role=role)
            p.add_source(COUNCIL_PAGE)
            image = councillor.xpath(".//img/@data-src")
            if image:
                p.image = image[0]
            p.add_contact("email", self.get_email(councillor))
            yield p
