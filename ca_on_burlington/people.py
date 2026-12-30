from utils import CanadianPerson as Person
from utils import CanadianScraper

COUNCIL_PAGE = "https://www.burlington.ca/en/council-and-city-administration/council-members-and-wards.aspx"
MAYOR_PAGE = "https://www.burlington.ca/en/council-and-city-administration/mayor.aspx"


class BurlingtonPersonScraper(CanadianScraper):
    def scrape(self):
        page = self.lxmlize(COUNCIL_PAGE)

        councillors = page.xpath(
            '//div[contains(@class, "usn_pod_textimage")]//a[contains(@href, "councillor")]/@href'
        )
        assert len(councillors), "No councillors found"
        for url in councillors:
            yield self.scrape_person(url)

        yield self.scrape_person(MAYOR_PAGE)

    def scrape_person(self, url):
        page = self.lxmlize(url)

        info = page.xpath("//h1")[0].text_content()
        if info.startswith("Mayor "):
            role, name = info.split(" ", 1)
            district = "Burlington"
        else:
            district_role, name = info.split(" - ", 1)
            district, role = district_role.rsplit(" ", 1)

        # The first number is the member's. The next is their assistant's.
        contact_node = page.xpath('//p[contains(., "Tel:")]')[0]
        # get_phone() loses extensions that follow a comma.
        phone = contact_node.xpath('.//text()[contains(., "905")]')[0]
        email = self.get_email(contact_node)
        image = page.xpath('//div[@class="image"]//img/@src')[0]

        p = Person(primary_org="legislature", name=name, role=role, district=district, image=image)
        p.add_contact("voice", phone, "legislature")
        p.add_contact("email", email)
        p.add_source(COUNCIL_PAGE)
        p.add_source(url)

        return p
