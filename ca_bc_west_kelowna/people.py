from utils import CanadianPerson as Person
from utils import CanadianScraper

COUNCIL_PAGE = "https://www.westkelownacity.ca/city-hall/mayor-and-council/contact-mayor-and-council/"


class WestKelownaPersonScraper(CanadianScraper):
    def scrape(self):
        page = self.lxmlize(COUNCIL_PAGE)
        members = page.xpath(
            '//a[contains(@class, "anchored-accordion-item")]'
            '[starts-with(normalize-space(), "Mayor ") or starts-with(normalize-space(), "Councillor ")]'
        )
        assert len(members), "No councillors found"

        seat_number = 0
        for member in members:
            role, name = member.text_content().strip().split(" ", 1)
            if role == "Mayor":
                district = "West Kelowna"
            else:
                seat_number += 1
                district = f"West Kelowna (seat {seat_number})"
            content = page.get_element_by_id(member.attrib["href"].split("#", 1)[1])
            contact = content.xpath('.//h4[starts-with(., "Contact ")]/following-sibling::ul[1]')

            p = Person(primary_org="legislature", name=name, district=district, role=role)
            p.add_source(COUNCIL_PAGE)

            image = content.xpath('.//div[contains(@class, "image")]//img/@src')
            if image:
                p.image = image[0]

            if contact:
                email = self.get_email(contact[0], error=False)
                if email:
                    p.add_contact("email", email)

                phone = self.get_phone(contact[0], area_codes=[250, 778, 236, 672], error=False)
                if phone:
                    p.add_contact("voice", phone, "legislature")

            yield p
