import re
from collections import defaultdict

from utils import CanadianPerson as Person
from utils import CanadianScraper

COUNCIL_PAGE = "https://www.haltonhills.ca/elected-officials"


class HaltonHillsPersonScraper(CanadianScraper):
    def scrape(self):
        page = self.lxmlize(COUNCIL_PAGE)
        members = page.xpath('//div[contains(@class, "title_column")][h2][.//@data-cfemail]')
        assert len(members), "No council members found"

        seat_numbers = defaultdict(int)
        for member in members:
            name = member.xpath("normalize-space(h2)")
            # Members are listed under headings like "Wards 1 & 2" and "Ward 1 Councillors".
            ward = member.xpath(
                'normalize-space(preceding::*[self::h1 or self::h2][starts-with(normalize-space(), "Ward")][1])'
            )
            if name.startswith("Mayor "):
                role, district = "Mayor", "Halton Hills"
            elif ward.startswith("Wards "):
                role, district = "Regional Councillor", ward.replace("&", "and")
            else:
                ward = re.search(r"Ward \d+", ward).group()
                seat_numbers[ward] += 1
                role, district = "Councillor", f"{ward} (seat {seat_numbers[ward]})"

            p = Person(primary_org="legislature", name=name.removeprefix("Mayor "), district=district, role=role)
            p.add_source(COUNCIL_PAGE)

            image = member.xpath("./following-sibling::div//img/@src")
            if image:
                p.image = image[0]

            email = self.get_email(member, error=False)
            if email:
                p.add_contact("email", email)

            phone = self.get_phone(member, error=False)
            if phone:
                p.add_contact("voice", phone, "legislature")

            yield p
