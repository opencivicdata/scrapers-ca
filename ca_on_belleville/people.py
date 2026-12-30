from collections import defaultdict

from utils import CanadianPerson as Person
from utils import CanadianScraper

COUNCIL_PAGE = "https://www.belleville.ca/en/city-hall/councillors.aspx"
MAYOR_PAGE = "https://www.belleville.ca/en/city-hall/mayors-office.aspx"


class BellevillePersonScraper(CanadianScraper):
    seat_numbers = defaultdict(int)

    def scrape(self):
        page = self.lxmlize(MAYOR_PAGE)

        node = page.xpath('//div[@class="inner c1-bg c1-bg-solid  "]')[0]
        bio = page.xpath('//div[@class="info col"]//div[@class="text base-text"]')[0].text_content()
        name = bio[: bio.find(" is")]
        phone = node.xpath(".//a[contains(@href, 'tel:')]")[0].text_content()
        email = self.get_email(node)
        image = page.xpath('//div[@class="text"]//img/@src')[0]

        p = Person(primary_org="legislature", name=name, district="Belleville", role="Mayor")
        p.add_source(MAYOR_PAGE)
        p.add_contact("voice", phone, "legislature")
        p.add_contact("email", email)
        p.image = image

        yield p

        page = self.lxmlize(COUNCIL_PAGE)
        wards = page.xpath('//section[contains(@class, "usn_cmp_accordiontab")][.//h2[contains(., "Ward")]]')
        assert len(wards), "No councillors found"
        for ward in wards:
            ward_name = ward.xpath('.//h2[contains(., "Ward")]')[0].text_content().strip()
            councillors = ward.xpath('.//p[contains(@class, "tab")]')
            assert len(councillors), f"No councillors found for {ward_name}"
            for councillor in councillors:
                self.seat_numbers[ward_name] += 1
                district = f"{ward_name} (seat {self.seat_numbers[ward_name]})"

                name = councillor.text_content().strip()
                info = councillor.xpath("./following-sibling::div[1]")[0]

                p = Person(primary_org="legislature", name=name, district=district, role="Councillor")
                p.add_source(COUNCIL_PAGE)
                p.add_contact("voice", self.get_phone(info).strip("/"), "legislature")
                p.add_contact("email", self.get_email(info))
                p.image = info.xpath(".//img/@src")[0]

                yield p
