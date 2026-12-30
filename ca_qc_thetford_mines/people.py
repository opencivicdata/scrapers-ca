import re

from utils import CanadianPerson as Person
from utils import CanadianScraper

COUNCIL_PAGE = "https://www.villethetford.ca/vie-municipale/elus-municipaux/"


class ThetfordMinesPersonScraper(CanadianScraper):
    def scrape(self):
        # The server doesn't send its intermediate certificate.
        page = self.lxmlize(COUNCIL_PAGE, verify=False)
        urls = page.xpath('//a[contains(., "Fiche complète")]/@href')
        assert len(urls), "No council members found"

        for url in urls:
            page = self.lxmlize(url, verify=False)
            contact = page.xpath('//p[@class="contact-elu"]')[0]
            name = contact.xpath("normalize-space(preceding::h2[1])")
            title = contact.xpath("normalize-space(preceding::h4[1])")

            if title.startswith("Maire"):
                role = "Maire"
                district = "Thetford Mines"
            else:
                role = "Conseiller"
                district = re.search(r"District \d+", title).group(0)

            p = Person(primary_org="legislature", name=name, district=district, role=role)
            p.add_source(COUNCIL_PAGE)
            p.add_source(url)

            image = page.xpath('//img[contains(@class, "wp-post-image")]/@src')
            if image:
                p.image = image[0]

            email = self.get_email(contact, error=False)
            if email:
                p.add_contact("email", email)

            phone = self.get_phone(contact, area_codes=[418, 581], error=False)
            if phone:
                p.add_contact("voice", phone, "legislature")

            yield p
