import re
from urllib.parse import urljoin

from utils import CanadianPerson as Person
from utils import CanadianScraper

COUNCIL_PAGE = "https://blainville.ca/ville/portrait-de-blainville/conseil-municipal"


class BlainvillePersonScraper(CanadianScraper):
    def scrape(self):
        page = self.lxmlize(COUNCIL_PAGE)
        members = page.xpath('//li[starts-with(@id, "rubrique")][.//h5]')
        assert len(members), "No council members found"

        for member in members:
            heading = member.xpath("normalize-space(.//h5)")
            name = member.xpath("normalize-space(.//h4)")

            if heading.startswith("Maire"):
                role = "Maire"
                district = "Blainville"
            else:
                role = "Conseiller"
                district = "District {}".format(re.search(r"\(no (\d+)\)", heading).group(1))

            p = Person(primary_org="legislature", name=name, district=district, role=role)
            p.add_source(COUNCIL_PAGE)

            style = member.xpath('string(.//div[@class="image"]/@style)')
            image = re.search(r"url\(([^)]+)\)", style)
            if image:
                p.image = urljoin(COUNCIL_PAGE, image.group(1))

            email = self.get_email(member, error=False)
            if email:
                p.add_contact("email", email)

            yield p
