import codecs

from utils import CanadianPerson as Person
from utils import CanadianScraper

COUNCIL_PAGE = "https://www.yellowknife.ca/city-council-and-mayor"


class YellowknifePersonScraper(CanadianScraper):
    def scrape(self):
        page = self.lxmlize(COUNCIL_PAGE)
        rows = page.xpath('//tr[.//a[@data-mail-to]][not(contains(., "All Members"))]')
        assert len(rows), "No council members found"

        images = {image.get("alt"): image.get("src") for image in page.xpath("//article//img")}
        headings = [heading.xpath("normalize-space()") for heading in page.xpath("//h3")]

        seat_number = 0
        for row in rows:
            name = row.xpath("normalize-space(./td[1])")

            if f"Mayor {name}" in headings:
                role = "Mayor"
                district = "Yellowknife"
            else:
                seat_number += 1
                role = "Councillor"
                district = f"Yellowknife (seat {seat_number})"

            p = Person(primary_org="legislature", name=name, district=district, role=role)
            p.add_source(COUNCIL_PAGE)

            email = codecs.decode(row.xpath("string(.//@data-mail-to)"), "rot_13")
            p.add_contact("email", email.replace("/at/", "@").replace("/dot/", "."))

            if name in images:
                p.image = images[name]

            yield p
