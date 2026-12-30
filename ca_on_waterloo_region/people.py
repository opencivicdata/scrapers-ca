from collections import defaultdict

from utils import CanadianPerson as Person
from utils import CanadianScraper

COUNCIL_PAGE = "https://www.regionofwaterloo.ca/government-and-council/council/council-members/"
CHAIR_PAGE = "https://www.regionofwaterloo.ca/government-and-council/council/council-chair/"
# The council pages don't identify the municipality that each councillor represents.
RESULTS_PAGE = "https://www.regionofwaterloo.ca/government-and-council/elections/election-results/"


class WaterlooPersonScraper(CanadianScraper):
    def scrape(self):
        areas = {}
        results_page = self.lxmlize(RESULTS_PAGE)
        for table in results_page.xpath('//table[contains(./thead, "Regional Councillor - City of ")]'):
            area = table.xpath("normalize-space(./thead//th[1])").split("City of ")[1].split(" (")[0]
            for row in table.xpath("./tbody/tr"):
                areas[row.xpath("normalize-space(./td[1])").lower()] = area
        for row in results_page.xpath('//table[contains(./thead, "Mayor")]/tbody/tr'):
            areas[row.xpath("normalize-space(./td[2])").lower()] = row.xpath("normalize-space(./td[1])")

        page = self.lxmlize(COUNCIL_PAGE)
        members = page.xpath(
            '//main//div[@class="info "][contains(./p[1], "Councillor") or contains(./p[1], "Regional Chair")]'
        )
        assert len(members), "No councillors found"

        profile_urls = {
            link.text_content().strip().removeprefix("Councillor "): link.get("href")
            for link in page.xpath('//a[contains(@href, "/council-members/councillor-")]')
        }

        seat_numbers = defaultdict(int)
        for member in members:
            heading = member.xpath("normalize-space(./p[1])")
            if heading.endswith("Regional Chair"):
                name = heading.removesuffix(" Regional Chair")
                role = "Chair"
                district = "Waterloo"
                url = CHAIR_PAGE
            else:
                name = heading.removesuffix(" Councillor")
                role = "Regional Councillor"
                district = areas[name.lower()]
                if district in ("Cambridge", "Kitchener", "Waterloo"):
                    seat_numbers[district] += 1
                    district = f"{district} (seat {seat_numbers[district]})"
                url = profile_urls[name]

            p = Person(primary_org="legislature", name=name, district=district, role=role)
            p.add_source(COUNCIL_PAGE)
            p.add_source(url)
            if role != "Chair":
                p.add_source(RESULTS_PAGE)

            image = self.lxmlize(url).xpath('//main//div[contains(@class, "left-col")]//img/@src')
            if image:
                p.image = image[0]
            p.add_contact("email", self.get_email(member))
            phone = self.get_phone(member, area_codes=[519, 226, 548], error=False)
            if phone:
                p.add_contact("voice", phone, "legislature")
            yield p
