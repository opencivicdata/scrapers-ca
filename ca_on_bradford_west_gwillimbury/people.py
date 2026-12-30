from utils import CanadianPerson as Person
from utils import CanadianScraper

COUNCIL_PAGE = "https://www.townofbwg.com/town-hall/council/council-members/"


class BradfordWestGwillimburyPersonScraper(CanadianScraper):
    def scrape(self):
        page = self.lxmlize(COUNCIL_PAGE)
        members = page.xpath(
            '//div[contains(concat(" ", normalize-space(@class), " "), " item ")]'
            '[.//p[contains(@class, "secondary-heading")]][.//a[contains(@href, "mailto:")]]'
        )
        assert len(members), "No council members found"

        for member in members:
            title = member.xpath('normalize-space(.//p[contains(@class, "secondary-heading")])')
            name = member.xpath('normalize-space(.//p[starts-with(@class, "heading")])')
            if title == "Mayor":
                role, district = "Mayor", "Bradford West Gwillimbury"
            elif title == "Deputy Mayor":
                role, district = "Deputy Mayor", "Bradford West Gwillimbury"
            else:
                role, district = title.split(": ", 1)

            p = Person(primary_org="legislature", name=name, district=district, role=role)
            p.add_source(COUNCIL_PAGE)

            email = self.get_email(member, error=False)
            if email:
                p.add_contact("email", email)

            phone = self.get_phone(member, error=False)
            if phone:
                p.add_contact("voice", phone, "legislature")

            yield p
