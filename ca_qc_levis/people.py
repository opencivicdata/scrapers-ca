import re

from django.template.defaultfilters import slugify

from utils import CanadianPerson as Person
from utils import CanadianScraper

COUNCIL_PAGE = "https://levis.ca/fr/ville/conseil-municipal/membres-du-conseil-municipal"
BOROUGHS = {
    "Desjardins": "Desjardins",
    "Chutes-de-la-Chaudière Est": "Les Chutes-de-la-Chaudière-Est",
    "Chutes-de-la-Chaudière Ouest": "Les Chutes-de-la-Chaudière-Ouest",
}


class LevisPersonScraper(CanadianScraper):
    def scrape(self):
        page = self.lxmlize(COUNCIL_PAGE)

        members = page.xpath('//div[@class="BlockMediaText__wrapper"][.//h3]')
        assert len(members), "No councillors found"
        for member in members:
            heading = member.xpath("normalize-space(.//h3)")
            name = member.xpath("normalize-space(.//strong)")
            if not name or "vacant" in name.lower():
                continue

            if heading.startswith("Maire"):
                posts = [("Maire", "Lévis")]
            else:
                posts = [("Conseiller", re.search(r"district \d+", heading).group(0).capitalize())]

            for item in member.xpath(".//li"):
                match = re.search(r"\APrésidente? du conseil d’arrondissement (.+)", item.text_content().strip())
                if match:
                    posts.append(("Président", BOROUGHS[match.group(1)]))

            for role, district in posts:
                p = Person(primary_org="legislature", name=name, district=district, role=role)
                p.add_source(COUNCIL_PAGE)
                image = member.xpath(".//img/@src")
                if image:
                    p.image = image[0]
                p.add_contact("email", self.get_email(member))
                if role == "Président":
                    p._related[0].extras["boundary_url"] = f"/boundaries/levis-boroughs/{slugify(district)}/"
                yield p
