import re

from utils import CanadianPerson as Person
from utils import CanadianScraper

MAYOR_PAGE = "https://www.ville.sorel-tracy.qc.ca/ville/vos-elus/maire"
COUNCIL_PAGE = "https://www.ville.sorel-tracy.qc.ca/ville/vos-elus/conseillers-et-conseilleres"


class SorelTracyPersonScraper(CanadianScraper):
    def scrape(self):
        page = self.lxmlize(MAYOR_PAGE)
        section = page.xpath('//section[.//blockquote[contains(., "actuel")]]')[0]
        name = re.search(r"est (?:M\.|Mme) (.+?)\.?$", section.xpath("normalize-space(.//blockquote)")).group(1)

        p = Person(primary_org="legislature", name=name, district="Sorel-Tracy", role="Maire")
        p.add_source(MAYOR_PAGE)

        image = section.xpath(".//img/@src")
        if image:
            p.image = image[0]

        email = self.get_email(section, error=False)
        if email:
            p.add_contact("email", email)

        yield p

        page = self.lxmlize(COUNCIL_PAGE)
        members = page.xpath('//li[contains(@class, "rubric ")][.//div[@class="rubric__subtitle"]]')
        assert len(members), "No councillors found"

        for member in members:
            name = re.sub(r"^(?:M\.|Mme) ", "", member.xpath('normalize-space(.//h2[@class="rubric__title"])'))
            subtitle = member.xpath('string(.//div[@class="rubric__subtitle"])')
            district = "District {}".format(re.search(r"District n°\s*(\d+)", subtitle).group(1))

            p = Person(primary_org="legislature", name=name, district=district, role="Conseiller")
            p.add_source(COUNCIL_PAGE)

            image = member.xpath('.//img[@class="rubric__picture-img"]/@src')
            if image:
                p.image = image[0]

            email = self.get_email(member, error=False)
            if email:
                p.add_contact("email", email)

            phone = re.search(r"\d{3}[\s-]\d{3}-\d{4}(?:, poste \d+)?", member.text_content())
            if phone:
                p.add_contact("voice", phone.group(0), "legislature")

            yield p
