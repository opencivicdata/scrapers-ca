import re

from utils import CanadianPerson as Person
from utils import CanadianScraper

COUNCIL_PAGE = "https://www.dieppe.ca/en/hotel-de-ville/maire-et-conseil-municipal/"
PAGES = {
    "Mayor": f"{COUNCIL_PAGE}bureau-du-maire/",
    "Councillor at Large": f"{COUNCIL_PAGE}conseillers-generaux/",
    "Councillor": f"{COUNCIL_PAGE}conseillers-de-quartier/",
}


class DieppePersonScraper(CanadianScraper):
    def scrape(self):
        for role, url in PAGES.items():
            page = self.lxmlize(url)
            members = page.xpath(
                '(//section[contains(@class, "usn_cmp_pods")])[1]//div[contains(@class, "usn_pod_textimage")]'
            )
            assert len(members), f"No members found on {url}"

            for seat_number, member in enumerate(members, 1):
                name = member.xpath('normalize-space(.//p[contains(@class, "heading")])')

                if role == "Mayor":
                    district = "Dieppe"
                elif role == "Councillor at Large":
                    district = f"Dieppe (seat {seat_number})"
                else:
                    district = re.search(r"Ward \d+", member.xpath("string(.//h5)")).group(0)

                p = Person(primary_org="legislature", name=name, district=district, role=role)
                p.add_source(url)

                image = member.xpath(".//img/@src")
                if image:
                    p.image = image[0]

                email = self.get_email(member, error=False)
                if email:
                    p.add_contact("email", email)

                phone = self.get_phone(member, area_codes=[506], error=False)
                if phone:
                    p.add_contact("voice", phone, "legislature")

                yield p
