from utils import CanadianPerson as Person
from utils import CanadianScraper

COUNCIL_PAGE = (
    "https://www.v3r.net/a-propos-de-la-ville/vie-democratique/conseil-municipal/maire-et-conseillers-municipaux"
)


class TroisRivieresPersonScraper(CanadianScraper):
    def scrape(self):
        page = self.lxmlize(COUNCIL_PAGE)

        urls = page.xpath('//a[contains(., "Voir la fiche")]/@href')
        assert len(urls), "No councillors found"
        for url in urls:
            profile = self.lxmlize(url).xpath('//main//div[contains(@class, "wp-block-columns")][.//h2]')[0]

            heading = profile.xpath("normalize-space(.//h2)")
            name = profile.xpath("normalize-space(.//h3)")
            if not name or "vacant" in name.lower():
                continue

            if heading.startswith("Maire"):
                role = "Maire"
                district = "Trois-Rivières"
            else:
                role = "Conseiller"
                preposition, district = heading.removeprefix("District ").split(" ", 1)
                district = f"{preposition.lower()} {district}"

            p = Person(primary_org="legislature", name=name, district=district, role=role)
            p.add_source(COUNCIL_PAGE)
            p.add_source(url)
            image = profile.xpath(".//figure//img/@src")
            if image:
                p.image = image[0]
            email = self.get_email(profile, error=False)
            if email:
                p.add_contact("email", email)
            yield p
