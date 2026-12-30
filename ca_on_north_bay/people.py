from utils import CanadianPerson as Person
from utils import CanadianScraper

COUNCIL_PAGE = "https://northbay.ca/city-government/mayor-council/meet-your-council/"


class NorthBayPersonScraper(CanadianScraper):
    def scrape(self):
        page = self.lxmlize(COUNCIL_PAGE)
        cards = page.xpath('//div[contains(concat(" ", normalize-space(@class), " "), " card ")][.//h5]')
        assert len(cards), "No councillors found"

        seat_number = 0
        for card in cards:
            name = card.xpath("normalize-space(.//h5)")
            role = card.xpath('normalize-space(.//p[@class="card-text"])')
            if role == "Mayor":
                district = "North Bay"
            else:
                seat_number += 1
                district = f"North Bay (seat {seat_number})"

            url = card.xpath(".//h5/a/@href")[0]
            contact = self.lxmlize(url).xpath('//div[@class="card-body"][./h2[contains(., "Contact Information")]]')[0]

            p = Person(primary_org="legislature", name=name, district=district, role=role)
            p.add_source(COUNCIL_PAGE)
            p.add_source(url)
            image = card.xpath(".//img/@src")
            if image:
                p.image = image[0]
            email = self.get_email(contact, error=False)
            if email:
                p.add_contact("email", email)
            for node in contact.xpath('.//p[contains(., "Telephone:")][contains(., "705")]'):
                # Remove the comma before the extension, for get_phone to match it.
                phone = self.get_phone(node.xpath('translate(string(), ",", "")'))
                p.add_contact("voice", phone, "legislature")
            yield p
