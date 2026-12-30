from utils import CanadianPerson as Person
from utils import CanadianScraper

COUNCIL_PAGE = "https://www.stthomas.ca/city-hall/council/meet-your-council/"


class StThomasPersonScraper(CanadianScraper):
    def scrape(self):
        page = self.lxmlize(COUNCIL_PAGE)
        members = page.xpath(
            '//div[contains(concat(" ", normalize-space(@class), " "), " item ")]'
            '[.//a[contains(@href, "/meet-your-council/")]][.//p[contains(@class, "heading")]]'
        )
        assert len(members), "No council members found"

        seat_number = 1
        for member in members:
            role, name = member.xpath('normalize-space(.//p[contains(@class, "heading")])').split(" ", 1)
            url = member.xpath('.//a[contains(@href, "/meet-your-council/")]/@href')[0]
            if role == "Mayor":
                district = "St. Thomas"
            else:
                district = f"St. Thomas (seat {seat_number})"
                seat_number += 1

            p = Person(primary_org="legislature", name=name, district=district, role=role)
            p.add_source(COUNCIL_PAGE)
            p.add_source(url)

            image = member.xpath(".//img/@src")
            if image:
                p.image = image[0]

            details = self.lxmlize(url).xpath('//p[contains(., "Email:")]')
            if details:
                email = self.get_email(details[0], error=False)
                if email:
                    p.add_contact("email", email)

                phone = self.get_phone(details[0], error=False)
                if phone:
                    p.add_contact("voice", phone, "legislature")

            yield p
