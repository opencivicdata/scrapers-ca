from utils import CanadianPerson as Person
from utils import CanadianScraper

COUNCIL_PAGE = "https://www.milton.ca/your-government/mayor-and-council/meet-the-mayor-and-council/"
MAYOR_PAGE = "https://www.milton.ca/your-government/mayor-and-council/meet-the-mayor-and-council/mayor-of-milton/"


class MiltonPersonScraper(CanadianScraper):
    def scrape(self):
        page = self.lxmlize(COUNCIL_PAGE)

        wards = page.xpath('//div[@class="text base-text "]//ul//li//a[contains(@href, "councillor")]')
        assert len(wards), "No wards found"
        for ward in wards:
            district = f'Ward {ward.text_content().split(" ")[1]}'
            url = ward.xpath("./@href")[0]
            page = self.lxmlize(url)
            councillors = page.xpath('//div[@class="info col"]')
            if not len(councillors):
                councillors = [page.xpath('//div[contains(@class, "OutlineElement")]')[1], page.xpath('//div[contains(@class, "OutlineElement")]//div')[0]]
            assert len(councillors), "No councillors found"
            for councillor in councillors:
                p = self.scrape_person(councillor, district, url)
                if p is not None:
                    yield p

        page = self.lxmlize(MAYOR_PAGE)
        info = page.xpath('//div[@class="info "]')[0]
        yield self.scrape_person(info, "Milton", MAYOR_PAGE)

    def scrape_person(self, node, district, source):
        try:
            role_name = node.xpath(".//h3/text()")[0].split(' ')
            role = ' '.join(role_name[:2])
            name = ' '.join(role_name[2:])
        except IndexError:
            role, name = node.xpath(".//h4/text()")[0].split(' ', 1)
        if "Vacant" in name:
            return None
        role = role.strip()
        if role == "Town Councillor":
            role = "Councillor"
        email_node = node.xpath('.//a/@href[contains(., "mailto")]')
        if email_node:
            email = self.get_email(node)
        p = Person(primary_org="legislature", name=name, district=district, role=role)
        p.add_source(source)
        if role != "Mayor":
            p.add_source(COUNCIL_PAGE)
            phone = self.get_phone(node)
        else:
            phone = p.clean_telephone_number(node.xpath('.//a[contains(./@href, "tel")]')[0].text_content())
        # No images on new site
        # p.image = node.xpath(".//img/@src")[0]
        if email_node:
            p.add_contact("email", email)
        p.add_contact("voice", phone, "legislature")

        return p
