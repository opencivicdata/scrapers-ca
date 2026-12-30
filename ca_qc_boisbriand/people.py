import re

from utils import CanadianPerson as Person
from utils import CanadianScraper

COUNCIL_PAGE = "https://www.ville.boisbriand.qc.ca/ville/vie-democratique/conseil-municipal"


class BoisbriandPersonScraper(CanadianScraper):
    def scrape(self):
        page = self.lxmlize(COUNCIL_PAGE)
        members = page.xpath(
            '//div[starts-with(@id, "accordion-")][.//span[@class="c-rubric-card__surtitle-text"]'
            '[starts-with(., "Maire") or starts-with(., "Conseill")]]'
        )
        assert len(members), "No council members found"

        for member in members:
            title = member.xpath('normalize-space(.//span[@class="c-rubric-card__surtitle-text"])')
            name = member.xpath('normalize-space(.//h2[@class="c-rubric-card__title"])')

            if title.startswith("Maire"):
                role = "Maire"
                district = "Boisbriand"
            else:
                role = "Conseiller"
                district = "District {}".format(re.search(r"\((\d+)\)", title).group(1))

            p = Person(primary_org="legislature", name=name, district=district, role=role)
            p.add_source(COUNCIL_PAGE)

            image = member.xpath('.//img[contains(@src, "/conseil-municipal/")]/@src')
            if image:
                p.image = image[0]

            email = self.get_email(member, error=False)
            if email:
                p.add_contact("email", email)

            # The number in the link can differ from the number displayed.
            phone = member.xpath('string(.//a[starts-with(@href, "tel:")])')
            if phone:
                p.add_contact("voice", phone, "legislature")

            yield p
