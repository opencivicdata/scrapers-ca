from utils import CanadianPerson as Person
from utils import CanadianScraper

COUNCIL_PAGE = "https://www.portcoquitlam.ca/our-government/city-council"


class PortCoquitlamPersonScraper(CanadianScraper):
    def scrape(self):
        page = self.lxmlize(COUNCIL_PAGE)
        # The menu lists the members, and can appear more than once.
        urls = dict.fromkeys(
            page.xpath(
                '//a[starts-with(., "Mayor ") or starts-with(., "Councillor ")][contains(@href, "/city-council/")]/@href'
            )
        )
        assert len(urls), "No councillors found"

        seat_number = 0
        for url in urls:
            member_page = self.lxmlize(url)
            role, name = member_page.xpath("normalize-space(//h1)").split(" ", 1)
            if role == "Mayor":
                district = "Port Coquitlam"
            else:
                seat_number += 1
                district = f"Port Coquitlam (seat {seat_number})"

            p = Person(primary_org="legislature", name=name, district=district, role=role)
            p.add_source(COUNCIL_PAGE)
            p.add_source(url)

            image = member_page.xpath('//div[contains(@class, "node__content")]//article//img/@src')
            if image:
                p.image = image[0]

            email = member_page.xpath('//div[contains(@class, "field--name-field-email")]')
            if email:
                p.add_contact("email", self.get_email(email[0]))

            phone = member_page.xpath('//div[contains(@class, "field--name-field-phone")]')
            if phone:
                p.add_contact("voice", self.get_phone(phone[0], area_codes=[604, 778, 236, 672]), "legislature")

            yield p
