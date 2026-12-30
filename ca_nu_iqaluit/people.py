import re

from utils import CanadianPerson as Person
from utils import CanadianScraper

COUNCIL_PAGE = "https://iqaluit.ca/city-hall/city-council"


class IqaluitPersonScraper(CanadianScraper):
    def scrape(self):
        page = self.lxmlize(COUNCIL_PAGE)
        headings = [strong.xpath("normalize-space()") for strong in page.xpath("//p/strong")]
        members = [match for heading in headings if (match := re.search(r"^(.*Mayor|Councillor) (.+)", heading))]
        assert members, "No council members found"

        seat_number = 0
        for member in members:
            title, name = member.groups()

            if title == "Mayor":
                role = "Mayor"
                district = "Iqaluit"
            else:
                seat_number += 1
                role = "Councillor"
                district = f"Iqaluit (seat {seat_number})"

            p = Person(primary_org="legislature", name=name, district=district, role=role)
            p.add_source(COUNCIL_PAGE)

            yield p
