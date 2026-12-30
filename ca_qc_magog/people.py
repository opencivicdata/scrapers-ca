import re

from utils import CanadianPerson as Person
from utils import CanadianScraper

COUNCIL_PAGE = "https://www.ville.magog.qc.ca/ville-de-magog/conseil-municipal/"


class MagogPersonScraper(CanadianScraper):
    def scrape(self):
        page = self.lxmlize(COUNCIL_PAGE)
        members = page.xpath(
            '//div[@class="vc_tta-panel"][.//a[contains(@class, "zippy")]'
            '[contains(., " - Maire") or contains(., " - Conseill")]]'
        )
        assert len(members), "No council members found"

        for member in members:
            name, title = member.xpath('normalize-space(.//a[contains(@class, "zippy")])').split(" - ", 1)

            if title.startswith("Maire"):
                role = "Maire"
                district = "Magog"
            else:
                role = "Conseiller"
                district = re.search(r"District \d+", title).group(0)

            p = Person(primary_org="legislature", name=name, district=district, role=role)
            p.add_source(COUNCIL_PAGE)

            image = member.xpath(".//img/@src")
            if image:
                p.image = image[0]

            email = self.get_email(member, error=False)
            if email:
                p.add_contact("email", email)

            phone = re.search(r"\d{3}\s\d{3}-\d{4}(?:, poste \d+)?", member.text_content())
            if phone:
                p.add_contact("voice", phone.group(0), "legislature")

            yield p
