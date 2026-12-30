import re

from utils import CanadianPerson as Person
from utils import CanadianScraper

COUNCIL_PAGE = "https://www.saint-eustache.ca/ville/vie-democratique/conseil-municipal"


class SaintEustachePersonScraper(CanadianScraper):
    def scrape(self):
        page = self.lxmlize(COUNCIL_PAGE)
        members = page.xpath(
            '//div[starts-with(@id, "accordion-")][.//span[@class="c-rubric-card__surtitle"]'
            '[starts-with(normalize-space(), "Maire") or starts-with(normalize-space(), "Conseill")]]'
        )
        assert len(members), "No council members found"

        for member in members:
            title = member.xpath('normalize-space(.//span[@class="c-rubric-card__surtitle"])')
            name = member.xpath('normalize-space(.//h3[@class="c-rubric-card__title"])')

            if title.startswith("Maire"):
                role = "Maire"
                district = "Saint-Eustache"
            else:
                role = "Conseiller"
                district = "District {}".format(re.search(r"District #(\d+)", title).group(1))

            p = Person(primary_org="legislature", name=name, district=district, role=role)
            p.add_source(COUNCIL_PAGE)

            image = member.xpath('.//img[contains(@class, "c-rubric-card__img")]/@data-src')
            if image:
                p.image = image[0]

            email = self.get_email(member, error=False)
            if email:
                p.add_contact("email", email)

            phone = self.get_phone(member, area_codes=[450, 579, 438, 514], error=False)
            if phone:
                p.add_contact("voice", phone, "legislature")

            yield p
