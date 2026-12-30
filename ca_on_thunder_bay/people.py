from utils import CanadianPerson as Person
from utils import CanadianScraper

COUNCIL_PAGE = "https://www.thunderbay.ca/city-hall/city-council/meet-your-city-council/"
CONTACT_PAGE = "https://www.thunderbay.ca/contacts-directory/"


class ThunderBayPersonScraper(CanadianScraper):
    def scrape(self):
        page = self.lxmlize(COUNCIL_PAGE)

        members = page.xpath('//main//section[contains(@class, "usn_cmp_pods")]//div[contains(@class, "item ")]')
        members = [member for member in members if member.xpath('.//p[contains(@class, "heading")]')]
        assert members, "No councillors found"

        seat_number = 0
        for member in members:
            section = member.xpath(
                'normalize-space(./ancestor::section[1]//div[contains(@class, "component-introduction")])'
            )
            name = member.xpath('normalize-space(.//p[starts-with(@class, "heading")])')
            if "vacant" in name.lower():
                continue

            if section == "Mayor":
                role = "Mayor"
                district = "Thunder Bay"
            elif section == "At-Large Councillors":
                seat_number += 1
                role = "Councillor at Large"
                district = f"Thunder Bay (seat {seat_number})"
            else:
                role = "Councillor"
                district = member.xpath('normalize-space(.//p[contains(@class, "secondary-heading")])')

            p = Person(primary_org="legislature", name=name, district=district, role=role)
            p.add_source(COUNCIL_PAGE)
            image = member.xpath(".//img/@src")
            if image:
                p.image = image[0]

            if role == "Mayor":
                contact = self.lxmlize(CONTACT_PAGE).xpath(
                    '//div[@class="gs-accordion-row"][starts-with(normalize-space(.//h3), "Mayor ")]'
                )[0]
                p.add_source(CONTACT_PAGE)
                p.add_contact("voice", self.get_phone(contact), "legislature")
                p.add_contact("email", contact.xpath(".//@data-emailaddress")[0])
            yield p
