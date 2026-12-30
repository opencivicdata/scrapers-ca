from utils import CanadianPerson as Person
from utils import CanadianScraper

COUNCIL_PAGE = "https://tofino.ca/your-government/council/mayor-council/"


class TofinoPersonScraper(CanadianScraper):
    def scrape(self):
        page = self.lxmlize(COUNCIL_PAGE)
        members = page.xpath(
            '//div[contains(concat(" ", @class, " "), " fl-col-content ")]'
            '[.//h3[starts-with(., "Mayor ") or starts-with(., "Councillor ")]][.//a[contains(@href, "mailto:")]]'
        )
        assert len(members), "No councillors found"

        seat_number = 0
        for member in members:
            role, name = member.xpath("normalize-space(.//h3)").split(" ", 1)
            if role == "Mayor":
                district = "Tofino"
            else:
                seat_number += 1
                district = f"Tofino (seat {seat_number})"

            p = Person(primary_org="legislature", name=name, district=district, role=role)
            p.add_source(COUNCIL_PAGE)

            image = member.xpath(".//img/@src")
            if image:
                p.image = image[0]

            email = self.get_email(member, error=False)
            if email:
                p.add_contact("email", email)

            yield p
