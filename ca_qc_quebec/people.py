import re

from django.template.defaultfilters import slugify

from utils import CanadianPerson as Person
from utils import CanadianScraper

COUNCIL_PAGE = "https://www.ville.quebec.qc.ca/apropos/gouvernance/conseil-municipal/membres.aspx"
# The site uses en dashes. Most division names use em dashes, except these.
DISTRICTS = {
    "Loretteville–Les Châtels": "Loretteville-Les Châtels",
    "Maizerets–Lairet": "Maizerets-Lairet",
    "Neufchâtel–Lebourgneuf": "Neufchâtel-Lebourgneuf",
    "Saules–Les Méandres": "Les Saules",
    "Vanier–Duberger": "Vanier-Duberger",
}


class QuebecPersonScraper(CanadianScraper):
    def scrape(self):
        page = self.lxmlize(COUNCIL_PAGE)

        councillors = page.xpath('//div[contains(@class, "membres-conseil-municipal")]/div')
        assert len(councillors), "No councillors found"
        for councillor in councillors:
            name = " ".join(
                councillor.xpath(f'normalize-space(./h3//*[@itemprop="{part}"])')
                for part in ("givenName", "familyName")
            )
            if "vacant" in councillor.xpath("string(./h3)").lower():
                continue

            district = councillor.xpath('normalize-space(.//a[contains(@href, "carte-district")])')
            if district:
                role = "Conseiller"
                district = re.search(r"District (?:de(?: la)?|du|des) (.+)\s\(\d+\)", district).group(1)
                districts = [DISTRICTS.get(district, district.replace("–", "—"))]
            else:
                role = "Maire"
                districts = ["Québec"]

            borough = re.search(r"Présidente? de l’[Aa]rrondissement (.+)", "\n".join(councillor.xpath("./p/text()")))
            if borough:
                borough = re.sub(r"\Ades ", "Les ", borough.group(1).strip())
                districts.append(borough.removeprefix("de ").replace("–", "—"))

            phone = councillor.xpath('string(./p[contains(., "Tél.")])').split(":")[1].replace(",", "")

            for i, district in enumerate(districts):
                p = Person(primary_org="legislature", name=name, district=district, role=role)
                p.add_source(COUNCIL_PAGE)
                p.image = councillor.xpath("./figure//@src")[0]
                p.add_contact("voice", phone, "legislature")
                if i:
                    slug = slugify(district.replace("—", "-"))
                    p._related[0].extras["boundary_url"] = f"/boundaries/quebec-boroughs/{slug}/"
                yield p
