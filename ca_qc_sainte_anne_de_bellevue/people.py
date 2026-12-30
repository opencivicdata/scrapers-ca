import re

from utils import CanadianPerson as Person
from utils import CanadianScraper

COUNCIL_PAGE = "https://www.ville.sainte-anne-de-bellevue.qc.ca/ville/vie-democratique/elus-municipaux"


class SainteAnneDeBellevuePersonScraper(CanadianScraper):
    def scrape(self):
        page = self.lxmlize(COUNCIL_PAGE)

        headings = page.xpath('//h2[starts-with(., "Maire") or starts-with(., "Conseill")]')
        assert len(headings), "No councillors found"
        for heading in headings:
            title = heading.text_content()
            name = heading.xpath("normalize-space(./following-sibling::p[1])")
            if not name or "vacant" in name.lower():
                continue

            if title.startswith("Maire"):
                role = "Maire"
                district = "Sainte-Anne-de-Bellevue"
            else:
                role = "Conseiller"
                district = re.search(r"district \d+", title).group(0).capitalize()

            p = Person(primary_org="legislature", name=name, district=district, role=role)
            p.add_source(COUNCIL_PAGE)
            # The photo is the last item before the next member's heading.
            image = heading.xpath(
                "./following::img[1][preceding::h2[normalize-space()][1] = $title]/@src", title=title
            )
            if image:
                p.image = image[0]
            p.add_contact("email", self.get_email(heading.xpath("./following-sibling::p[2]")[0]))
            yield p
