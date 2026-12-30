import re

from utils import CanadianPerson as Person
from utils import CanadianScraper

COUNCIL_PAGE = "https://www.septiles.ca/fr/membres-du-conseil_92/"


class SeptIlesPersonScraper(CanadianScraper):
    def scrape(self):
        page = self.lxmlize(COUNCIL_PAGE, encoding="utf-8")
        members = page.xpath('//tr[./td[2]//strong][./td[2]//a[starts-with(@href, "mailto:")]][not(.//tr)]')
        assert len(members), "No council members found"

        for member in members:
            cell = member.xpath("./td[2]")[0]
            name = cell.xpath("normalize-space(.//strong)")
            district = re.search(r"District\s+(\d+)", cell.text_content())

            if district:
                role = "Conseiller"
                district = f"District {district.group(1)}"
            else:
                role = "Maire"
                district = "Sept-Îles"

            p = Person(primary_org="legislature", name=name, district=district, role=role)
            p.add_source(COUNCIL_PAGE)
            p.add_contact("email", self.get_email(cell))

            image = member.xpath("./td[1]//img/@src")
            if image:
                p.image = image[0]

            yield p
