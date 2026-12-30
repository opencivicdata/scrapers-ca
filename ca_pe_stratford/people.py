import re
from collections import defaultdict

from utils import CanadianPerson as Person
from utils import CanadianScraper

COUNCIL_PAGE = "https://townofstratford.ca/government-services/contact-town-of-stratford/mayor-council/"


class StratfordPersonScraper(CanadianScraper):
    def scrape(self):
        seat_numbers = defaultdict(int)
        page = self.lxmlize(COUNCIL_PAGE)

        members = page.xpath('//p[contains(strong, "Mayor ") or starts-with(strong, "Councillor ")]')
        assert len(members), "No councillors found"
        for member in members:
            title, name = re.match(
                r"((?:Deputy )?Mayor|Councillor) (.+)", member.xpath("normalize-space(./strong)")
            ).groups()

            if title == "Mayor":
                role = "Mayor"
                district = "Stratford"
            else:
                role = "Councillor"
                area = re.search(r"Ward \d+,\s*(.+)", member.xpath("string(./strong/following-sibling::text()[1])"))
                area = area.group(1).strip().replace("’", "'")
                seat_numbers[area] += 1
                district = f"{area} (seat {seat_numbers[area]})"

            p = Person(primary_org="legislature", name=name, district=district, role=role)
            p.add_source(COUNCIL_PAGE)
            image = member.xpath("./ancestor::div[figure][1]//img/@src")
            if image:
                p.image = image[0]
            phone = self.get_phone(member, area_codes=[902], error=False)
            if phone:
                p.add_contact("voice", phone, "legislature")
            p.add_contact("email", self.get_email(member))
            yield p
