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
        if "Mayor" in info:
            role, name = info.split(" ", 1)
            name = name.split(" ", 1)[1]
            role = "Mayor"
            district = "Burlington"
        else:
            district_role, name = info.split(" - ", 1)
            district_name, district_number, role = district_role.split(" ", 2)
            district = f'{district_name} {district_number}'

        try:
          contact_node = page.xpath('//div[@class="info col"]')[1]
        except IndexError:
          contact_node = page.xpath('//div[@class="info text-left"]')[0]
        phone = self.get_phone(contact_node)
        email = self.get_email(contact_node)
        image = page.xpath('//div[@class="image"]//img/@src')[0]

        p = Person(primary_org="legislature", name=name, role=role, district=district, image=image)
        p.add_contact("voice", phone, "legislature")
        p.add_contact("email", email)
        p.add_source(COUNCIL_PAGE)
        p.add_source(url)

        return p
