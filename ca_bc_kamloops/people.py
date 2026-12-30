from utils import CanadianPerson as Person
from utils import CanadianScraper

COUNCIL_PAGE = "https://www.kamloops.ca/city-hall/city-council/council-bios-contact-information"


class KamloopsPersonScraper(CanadianScraper):
    def scrape(self):
        page = self.lxmlize(COUNCIL_PAGE)
        headings = page.xpath("//h3[starts-with(., 'Mayor ') or starts-with(., 'Councillor ')]")
        assert len(headings), "No councillors found"

        seat_number = 0
        for heading in headings:
            role, name = heading.text_content().strip().split(" ", 1)
            if role == "Mayor":
                district = "Kamloops"
            else:
                seat_number += 1
                district = f"Kamloops (seat {seat_number})"

            # Each member's content is between their heading and the next.
            position = len(heading.xpath("./preceding-sibling::h3")) + 1
            section = f"./following-sibling::*[count(preceding-sibling::h3) = {position}]"
            contact = heading.xpath(f'{section}[contains(., "Contact:")]')

            p = Person(primary_org="legislature", name=name, district=district, role=role)
            p.add_source(COUNCIL_PAGE)

            image = heading.xpath(f"{section}//img/@src")
            if image:
                p.image = image[0]

            if contact:
                email = self.get_email(contact[0], error=False)
                if email:
                    p.add_contact("email", email)

                phone = self.get_phone(contact[0], area_codes=[250, 236, 778, 672], error=False)
                if phone:
                    p.add_contact("voice", phone, "legislature")

            yield p
