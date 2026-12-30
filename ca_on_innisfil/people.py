from utils import CanadianPerson as Person
from utils import CanadianScraper

COUNCIL_PAGE = "https://www.innisfil.ca/government-administration/council-committees/members-council"


class InnisfilPersonScraper(CanadianScraper):
    def scrape(self):
        page = self.lxmlize(COUNCIL_PAGE)
        members = page.xpath('//div[contains(@class, "views-row")][.//h3/a[contains(@href, "/members-council/")]]')
        assert len(members), "No council members found"

        for member in members:
            name = member.xpath("normalize-space(.//h3)")
            position = self.get_field(member, "position")
            if position == "Mayor":
                role, district = "Mayor", "Innisfil"
            elif position == "Deputy Mayor":
                role, district = "Deputy Mayor", "Innisfil"
            else:
                role, district = "Councillor", self.get_field(member, "ward")

            p = Person(primary_org="legislature", name=name, district=district, role=role)
            p.add_source(COUNCIL_PAGE)

            image = member.xpath(".//img/@src")
            if image:
                p.image = image[0]

            email = self.get_email(member, error=False)
            if email:
                p.add_contact("email", email)

            # For example: "705-555-0100 ext. 1234 | 705-555-0199 (cell)"
            for phone in filter(None, self.get_field(member, "phone").split("|")):
                contact_type = "cell" if "(cell)" in phone else "voice"
                p.add_contact(contact_type, phone.replace("(cell)", ""), "legislature")

            yield p

    def get_field(self, member, field):
        return member.xpath(
            'normalize-space(.//div[contains(@class, $class)]//span[contains(@class, "field-content")])',
            **{"class": f"views-field-field-{field}"},
        )
