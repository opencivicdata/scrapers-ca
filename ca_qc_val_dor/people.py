from utils import CanadianPerson as Person
from utils import CanadianScraper

COUNCIL_PAGE = "https://ville.valdor.qc.ca/conseil-municipal"


class ValDorPersonScraper(CanadianScraper):
    def scrape(self):
        page = self.lxmlize(COUNCIL_PAGE)
        members = page.xpath(
            '//div[contains(@class, "c-team-list_grid")][./div[contains(@class, "c-team-list_item_infos")]]'
        )
        assert len(members) == 9, "Expected 9 council members"
        for member in members:
            name = member.xpath('normalize-space(.//h2[contains(@class, "c-team-list_item_title")])')
            district_number = member.xpath('.//span[@class="c-team-list_item_district_value"]/text()')
            if district_number:
                role = "Conseiller"
                district = f"District {district_number[0].strip()}"
            else:
                role = "Maire"
                district = "Val-d'Or"
            p = Person(primary_org="legislature", name=name, district=district, role=role)
            p.add_source(COUNCIL_PAGE)
            p.image = member.xpath(".//img/@src")[0]
            yield p
