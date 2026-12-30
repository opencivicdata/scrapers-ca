import re

from utils import CanadianPerson as Person
from utils import CanadianScraper

COUNCIL_PAGE = "https://www.conceptionbaysouth.ca/council/councillors/"
WARDS = {"One": 1, "Two": 2, "Three": 3, "Four": 4}


class ConceptionBaySouthPersonScraper(CanadianScraper):
    def scrape(self):
        page = self.lxmlize(COUNCIL_PAGE)
        members = page.xpath('//article[@class="card"][./sub]')
        assert len(members), "No council members found"

        seat_number = 0
        for member in members:
            name = member.xpath("normalize-space(./h1)")
            area = member.xpath("normalize-space(./p)")

            if member.xpath("normalize-space(./sub)") == "Mayor":
                role = "Mayor"
                district = "Conception Bay South"
            elif area == "At Large":
                seat_number += 1
                role = "Councillor at Large"
                district = f"Conception Bay South (seat {seat_number})"
            else:
                role = "Councillor"
                ward = re.search(r"Ward (\w+)", area).group(1)
                district = f"Ward {WARDS.get(ward, ward)}"

            p = Person(primary_org="legislature", name=name, district=district, role=role)
            p.add_source(COUNCIL_PAGE)

            image = member.xpath("./img/@data-breeze")
            if image:
                p.image = image[0]

            email = self.get_email(member, error=False)
            if email:
                p.add_contact("email", email)

            phone = self.get_phone(member, area_codes=[709], error=False)
            if phone:
                p.add_contact("voice", phone, "legislature")

            yield p
