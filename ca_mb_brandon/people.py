from utils import CanadianPerson as Person
from utils import CanadianScraper

COUNCIL_PAGE = "https://www.brandon.ca/city-hall/mayor-and-council/meet-the-mayor-and-councillors/"


class BrandonPersonScraper(CanadianScraper):
    def scrape(self):
        page = self.lxmlize(COUNCIL_PAGE)
        members = page.xpath(
            '//div[contains(concat(" ", normalize-space(@class), " "), " item ")]'
            '[.//p[normalize-space()="The Mayor" or starts-with(normalize-space(), "Councillor Ward ")]]'
        )
        assert len(members), "No council members found"

        for member in members:
            title = member.xpath('normalize-space(.//p[contains(@class, "heading")])')
            name = member.xpath("normalize-space(.//strong)")
            if title == "The Mayor":
                role, district = "Mayor", "Brandon"
            else:
                role, district = title.split(" ", 1)

            p = Person(primary_org="legislature", name=name, district=district, role=role)
            p.add_source(COUNCIL_PAGE)
            p.add_source(member.xpath('.//a[contains(@href, "/meet-the-mayor-and-councillors/")]/@href')[0])

            image = member.xpath(".//img/@src")
            if image:
                p.image = image[0]

            # The name and email can be in the same element, without a space between them.
            email = member.xpath('.//text()[contains(., "@")]')
            if email:
                p.add_contact("email", email[0])

            phone = self.get_phone(member, area_codes=[204, 431, 584], error=False)
            if phone:
                p.add_contact("voice", phone, "legislature")

            yield p
