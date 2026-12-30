import re
from collections import defaultdict
from urllib.parse import unquote

from utils import CanadianPerson as Person
from utils import CanadianScraper

MAYOR_PAGE = "https://www.stcatharines.ca/council-and-administration/mayor-and-council/mayor-s-office/"
COUNCIL_PAGE = "https://www.stcatharines.ca/council-and-administration/mayor-and-council/ward-councillors/"

WARD_NAMES = {
    "Ward 1": "Merritton",
    "Ward 2": "St. Andrew's",
    "Ward 3": "St. George's",
    "Ward 4": "St. Patrick's",
    "Ward 5": "Grantham",
    "Ward 6": "Port Dalhousie",
}


class StCatharinesPersonScraper(CanadianScraper):
    def scrape(self):
        page = self.lxmlize(MAYOR_PAGE)
        bio = page.xpath(
            'normalize-space(//p[starts-with(normalize-space(), "Mayor ")][contains(., " has served as ")])'
        )
        name = re.search(r"^Mayor (.+?) has served as ", bio).group(1)

        p = Person(primary_org="legislature", name=name, district="St. Catharines", role="Mayor")
        p.add_source(MAYOR_PAGE)
        image = page.xpath('//img[contains(@alt, "Mayor")]/@src')
        if image:
            p.image = image[0]
        # The links have no extension and no mailto: scheme, so use the text.
        phone = self.get_phone(page.xpath('translate(string(//p[contains(., "You can reach Mayor")]), ",", "")'))
        p.add_contact("voice", phone, "legislature")
        email = self.get_email(page, '//p[contains(., "via email")]', error=False)
        if email:
            p.add_contact("email", email)
        yield p

        page = self.lxmlize(COUNCIL_PAGE)
        cards = page.xpath(
            '//div[contains(@class, "usn_pod")][.//p[contains(@class, "heading")][starts-with(normalize-space(), "Coun")]]'
        )
        assert len(cards), "No councillors found"

        seat_numbers = defaultdict(int)
        for card in cards:
            name = card.xpath('normalize-space(.//p[contains(@class, "heading")])').split(" ", 1)[1]
            ward = re.search(r"Ward \d", card.text_content()).group()
            ward_name = WARD_NAMES[ward]
            seat_numbers[ward_name] += 1
            district = f"{ward_name} (seat {seat_numbers[ward_name]})"

            p = Person(primary_org="legislature", name=name, district=district, role="Councillor")
            p.add_source(COUNCIL_PAGE)
            phone = self.get_phone(card, error=False)
            if phone:
                p.add_contact("voice", unquote(phone), "legislature")
            email = self.get_email(card, error=False)
            if email:
                p.add_contact("email", email)
            yield p
