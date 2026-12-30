import re

from utils import CanadianPerson as Person
from utils import CanadianScraper

COUNCIL_PAGE = "https://www.caledon.ca/en/government/mayor-and-council"


class CaledonPersonScraper(CanadianScraper):
    def scrape(self):
        page = self.lxmlize(COUNCIL_PAGE)
        members = page.xpath(
            '//div[@class="advanced-column"][img]//a[contains(., "Mayor ") or contains(., "Councillor ")]'
        )
        assert len(members), "No councillors found"

        for member in members:
            text = " ".join(member.text_content().split())
            district, role, name = re.search(
                r"\A(?:(Wards? [\d, &]+) )?(Mayor|Regional Councillor|Councillor) (.+)\Z", text
            ).groups()
            if role == "Mayor":
                districts = ["Caledon"]
            else:
                districts = [f"Ward {ward_number}" for ward_number in re.findall(r"\d", district)]

            url = member.attrib["href"]
            image = member.xpath('./ancestor::div[@class="advanced-column"]/img/@src')[0]
            page = self.lxmlize(url)
            email = self.get_email(page, '//div[@class="cu-contact-entry"]')
            phone = page.xpath('//p//a[contains(., "905-584-2272")]')

            for district in districts:
                p = Person(primary_org="legislature", name=name, district=district, role=role, image=image)
                p.add_source(COUNCIL_PAGE)
                p.add_source(url)
                p.add_contact("email", email)
                if phone:
                    p.add_contact("voice", phone[0].text_content(), "legislature")
                yield p
