import re

from utils import CanadianPerson as Person
from utils import CanadianScraper

COUNCIL_PAGE = "https://ajax.ca/town-hall/leadership-council/mayor-council/meet-your-mayor-council"
BROWSER_USER_AGENT = (
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126 Safari/537.36"
)


class AjaxPersonScraper(CanadianScraper):
    def scrape(self):
        page = self.lxmlize(COUNCIL_PAGE, user_agent=BROWSER_USER_AGENT)

        # The photos are in cards, separate from the accordions with the contact information.
        images = {
            card.xpath("normalize-space(.//*[self::h3 or self::h4])"): card.xpath(".//img/@src")
            for card in page.xpath('//div[contains(@class, "column-style--cards")]')
        }

        councillors = page.xpath(
            '//button[contains(@class, "accordion--btn")][contains(., "Ward") or contains(., "Mayor")]'
        )
        assert len(councillors), "No councillors found"
        for button in councillors:
            title = button.xpath("normalize-space(.//h3)")
            # The separator between the name and role is sometimes missing.
            match = re.search(
                r"^(.+?)(?: [-–])? (?:Deputy Mayor and )?((?:Regional )?Councillor) (Ward \d+)$",
                title,
            )
            if match:
                name, role, district = match.groups()
            elif title.startswith("Mayor "):
                name, role, district = title.removeprefix("Mayor "), "Mayor", "Ajax"
            else:
                continue

            p = Person(primary_org="legislature", name=name, district=district, role=role)
            p.add_source(COUNCIL_PAGE)

            content = page.get_element_by_id(button.attrib["aria-controls"])
            email = self.get_email(content, error=False)
            if email:
                p.add_contact("email", email)
            phone = self.get_phone(content, area_codes=[905, 289, 365], error=False)
            if phone:
                p.add_contact("cell", phone, "legislature")
            if images.get(name):
                p.image = images[name][0]

            yield p
