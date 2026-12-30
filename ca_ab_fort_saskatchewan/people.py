from utils import CanadianPerson as Person
from utils import CanadianScraper

COUNCIL_PAGE = "https://www.fortsask.ca/city-hall/city-council/members-of-city-council/"


class FortSaskatchewanPersonScraper(CanadianScraper):
    def scrape(self):
        page = self.lxmlize(COUNCIL_PAGE, verify=False)
        members = page.xpath(
            '//a[contains(@href, "/members-of-city-council/")][.//p[contains(@class, "heading")]][.//img]'
        )
        assert members, "No council members found"

        seat = 0
        for member in members:
            role, name = member.xpath('normalize-space(.//p[contains(@class, "heading")])').split(" ", 1)
            if role == "Mayor":
                district = "Fort Saskatchewan"
            else:
                seat += 1
                district = f"Fort Saskatchewan (seat {seat})"

            url = member.attrib["href"]
            contact = self.lxmlize(url, verify=False).xpath('//p[contains(., "Email:")]')[0]
            phone = self.get_phone(contact, error=False)

            p = Person(primary_org="legislature", name=name, district=district, role=role)
            p.add_source(COUNCIL_PAGE)
            p.add_source(url)
            p.add_contact("email", self.get_email(contact))
            if phone:
                p.add_contact("voice", phone, "legislature")
            p.image = member.xpath(".//img/@src")[0]
            yield p
