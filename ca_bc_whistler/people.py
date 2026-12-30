from utils import CanadianPerson as Person
from utils import CanadianScraper

COUNCIL_PAGE = "https://www.whistler.ca/mayor-council/your-council/"


class WhistlerPersonScraper(CanadianScraper):
    def scrape(self):
        page = self.lxmlize(COUNCIL_PAGE, user_agent="Mozilla/5.0")
        headings = page.xpath('//h2[starts-with(., "Mayor ") or starts-with(., "Councillor ")]')
        assert len(headings), "No councillors found"

        seat_number = 0
        for heading in headings:
            role, name = heading.text_content().strip().split(" ", 1)
            if role == "Mayor":
                district = "Whistler"
            else:
                seat_number += 1
                district = f"Whistler (seat {seat_number})"

            # Each member's content is between their heading and the next.
            position = len(heading.xpath("./preceding-sibling::h2")) + 1
            section = f"./following-sibling::*[count(preceding-sibling::h2) = {position}]"
            contact = heading.xpath(f'{section}[contains(., "@whistler.ca")]')

            p = Person(primary_org="legislature", name=name, district=district, role=role)
            p.add_source(COUNCIL_PAGE)

            image = heading.xpath(f"{section}//img/@src")
            if image:
                p.image = image[0]

            if contact:
                email = self.get_email(contact[0], error=False)
                if email:
                    p.add_contact("email", email)

                phone = self.get_phone(contact[0], area_codes=[604, 778, 236, 672], error=False)
                if phone:
                    p.add_contact("voice", phone, "legislature")

            yield p
