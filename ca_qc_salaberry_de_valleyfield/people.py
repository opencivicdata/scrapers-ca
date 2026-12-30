import re

from utils import CanadianPerson as Person
from utils import CanadianScraper

COUNCIL_PAGE = "https://www.ville.valleyfield.qc.ca/conseil-municipal"
# The default user agent gets a 429 response.
USER_AGENT = (
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126 Safari/537.36"
)


class SalaberryDeValleyfieldPersonScraper(CanadianScraper):
    def scrape(self):
        page = self.lxmlize(COUNCIL_PAGE, user_agent=USER_AGENT)
        members = page.xpath('//article[contains(@class, "cards")][.//a[contains(@href, "/conseil-municipal/")]]')
        assert len(members), "No council members found"

        for member in members:
            name = member.xpath("normalize-space(.//h3)")
            url = member.xpath("string(.//h3/a/@href)")

            if member.xpath('normalize-space(.//div[@class="cards__stripe"])').startswith("Maire"):
                role = "Maire"
                district = "Salaberry-de-Valleyfield"
            else:
                role = "Conseiller"
                text = member.xpath('string(.//div[@class="cards__smalltext"])')
                district = "District {}".format(re.search(r"District #(\d+)", text).group(1))

            p = Person(primary_org="legislature", name=name, district=district, role=role)
            p.add_source(COUNCIL_PAGE)
            p.add_source(url)

            image = member.xpath(".//img/@data-src")
            if image:
                p.image = image[0]

            profile = self.lxmlize(url, user_agent=USER_AGENT).xpath(
                '//section[.//*[contains(@class, "memberteam__picture")]]'
            )[0]

            email = self.get_email(profile, error=False)
            if email:
                p.add_contact("email", email)

            phone = self.get_phone(profile, area_codes=[450, 579, 438, 514], error=False)
            if phone:
                p.add_contact("voice", phone, "legislature")

            yield p
