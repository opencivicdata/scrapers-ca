from utils import CanadianPerson as Person
from utils import CanadianScraper

COUNCIL_PAGE = "https://www.nanaimo.ca/your-government/city-council/contact-mayor-and-council"


class NanaimoPersonScraper(CanadianScraper):
    def scrape(self):
        page = self.lxmlize(COUNCIL_PAGE)
        members = page.xpath(
            '//div[contains(concat(" ", normalize-space(@class), " "), " sf_cols ")]'
            '[.//img[starts-with(@alt, "Mayor ") or starts-with(@alt, "Councillor ")] and .//strong]'
        )
        assert len(members), "No councillors found"

        seat_number = 0
        for member in members:
            name = member.xpath("normalize-space(.//strong)")
            role = member.xpath(".//img/@alt")[0].split(" ", 1)[0]
            if role == "Mayor":
                district = "Nanaimo"
            else:
                seat_number += 1
                district = f"Nanaimo (seat {seat_number})"

            p = Person(primary_org="legislature", name=name, district=district, role=role)
            p.add_source(COUNCIL_PAGE)

            image = member.xpath(".//img/@src")
            if image:
                p.image = image[0]

            email = self.get_email(member, error=False)
            if email:
                p.add_contact("email", email)

            phone = self.get_phone(member, area_codes=[250, 236, 778, 672], error=False)
            if phone:
                p.add_contact("voice", phone, "legislature")

            yield p
