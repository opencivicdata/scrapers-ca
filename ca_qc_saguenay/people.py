from utils import CanadianPerson as Person
from utils import CanadianScraper

COUNCIL_PAGE = "https://ville.saguenay.ca/la-ville-et-vie-democratique/conseils-municipaux-et-darrondissement/membres-des-conseils"


class SaguenayPersonScraper(CanadianScraper):
    def scrape(self):
        page = self.lxmlize(COUNCIL_PAGE)

        headings = page.xpath('//h3[starts-with(., "District ") or normalize-space() = "Cabinet du maire"]')
        assert len(headings), "No councillors found"
        for heading in headings:
            # The articles are nested, because their tags aren't closed.
            photo, info = heading.xpath("./following::tr[1]/td")
            name = info.xpath("normalize-space(./text()[1])")
            if not name or "vacant" in name.lower():
                continue

            district = heading.text_content().strip()
            if district.startswith("District"):
                role = "Conseiller"
            else:
                role = "Maire"
                district = "Saguenay"

            p = Person(primary_org="legislature", name=name, district=district, role=role)
            p.add_source(COUNCIL_PAGE)
            image = photo.xpath(".//img/@src")
            if image:
                p.image = image[0]
            p.add_contact("voice", self.get_phone(info, area_codes=[418]), "legislature")
            p.add_contact("email", self.get_email(info))
            yield p
