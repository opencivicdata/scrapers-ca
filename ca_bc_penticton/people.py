from utils import CanadianPerson as Person
from utils import CanadianScraper

COUNCIL_PAGE = "https://www.penticton.ca/city-hall/city-council/meet-your-city-council"


class PentictonPersonScraper(CanadianScraper):
    def scrape(self):
        page = self.lxmlize(COUNCIL_PAGE)
        members = page.xpath('//div[contains(@class, "views-row")][.//h3/a[contains(@href, "/staff-directory/")]]')
        assert len(members), "No councillors found"

        seat_number = 0
        for member in members:
            link = member.xpath(".//h3/a")[0]
            name = link.text_content().strip()
            role = (
                "Mayor"
                if member.xpath('normalize-space(.//div[@class="list-item__field"])') == "Mayor"
                else "Councillor"
            )
            if role == "Mayor":
                district = "Penticton"
            else:
                seat_number += 1
                district = f"Penticton (seat {seat_number})"
            url = link.attrib["href"]
            member_page = self.lxmlize(url)

            p = Person(primary_org="legislature", name=name, district=district, role=role)
            p.add_source(COUNCIL_PAGE)
            p.add_source(url)

            image = member_page.xpath('//div[contains(@class, "field--name-field-council-image")]//img/@src')
            if image:
                p.image = image[0]

            email = member_page.xpath('//div[contains(@class, "field--name-field-email")]')
            if email:
                p.add_contact("email", self.get_email(email[0]))

            yield p
