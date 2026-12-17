import json
import re

from utils import CanadianPerson as Person
from utils import CanadianScraper

COUNCIL_PAGE = "https://www.oshawa.ca/city-hall/city-council/council-members/"


class OshawaPersonScraper(CanadianScraper):
    def scrape(self):
        page = self.lxmlize(COUNCIL_PAGE)
        councillors = page.xpath('//section[@class="content component usn_cmp_pods base-bg base-bg-solid  "]//div[@class="container"]//div[contains(@class, "component-main")]//div[contains(@class, "inner")]')

        assert len(councillors), "No councillors found"
        for councillor in councillors:
            name = councillor.xpath('.//div[@class="info "]//p[@class="heading sm c3-heading "]')[0].text_content()

            info = councillor.xpath('.//div[@class="info "]//div[@class="text c3-text"]//p')[0].text_content()
            if "Mayor" in info:
                role = "Mayor"
                district = "Oshawa"
            else:
                try:
                    district, role_name = re.split(', ', info, maxsplit=1)
                except ValueError:
                    district_role = re.split(' ', info)
                    district = ' '.join(district_role[:2])
                    role = ' '.join(district_role[2:])
                    print(f'DISTRICT: {district} ROLE: {role}')
                role = "Regional Councillor" if "Regional" in role_name else "Councillor"

            photo_url = councillor.xpath(".//picture//img/@src")[0]
            phone = self.get_phone(councillor)
            links = councillor.xpath(".//a/@href")
            data = councillor.xpath('.//div[@class="info "]//div[@class="text c3-text"]//a[contains(@href, "mailto")]/@href')[0] # TODO: Fix/check this
            email = data.replace("mailto:", "")

            p = Person(primary_org="legislature", name=name, district=district, role=role, image=photo_url)
            p.add_source(COUNCIL_PAGE)
            p.add_contact("voice", phone, "legislature")
            p.add_contact("email", email)
            for link in dict.fromkeys(links):
                if "mail" not in link:
                    p.add_link(link)
            yield p
