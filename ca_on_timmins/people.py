import re
from urllib.parse import urljoin

from utils import CanadianPerson as Person
from utils import CanadianScraper

LISTING_URL = "https://www.timmins.ca/how_do_i_/contact_an_elected_official"
MAYOR_URL = "https://www.timmins.ca/our_services/city_hall/mayor_and_council/mayors_office/"
REGEXP_NAMESPACE = {"re": "http://exslt.org/regular-expressions"}
BROWSER_USER_AGENT = (
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126 Safari/537.36"
)


class TimminsPersonScraper(CanadianScraper):
    def scrape(self):
        # Mayor is not on the contact listing page — fetch separately
        mpage = self.lxmlize(MAYOR_URL, user_agent=BROWSER_USER_AGENT)
        name_h = mpage.xpath("//h1")
        mayor_name = name_h[0].text_content().strip() if name_h else ""
        if not mayor_name or "Mayor" in mayor_name:
            text = " ".join(mpage.xpath("//body//text()"))
            m = re.search(r"Mayor\s+([A-Z][A-Za-z' -]+)", text)
            mayor_name = m.group(1).strip() if m else ""
        assert mayor_name, "Mayor name not found"
        mayor_email = self.get_email(mpage, error=False)
        mayor_phone = self.get_phone(mpage.xpath("//main")[0], area_codes=[705], error=False)
        mayor_image = mpage.xpath('//img[contains(@src,"/City%20Hall/")]/@src')
        p = Person(primary_org="legislature", name=mayor_name, district="Timmins", role="Mayor")
        p.add_source(MAYOR_URL)
        if mayor_email:
            p.add_contact("email", mayor_email)
        if mayor_phone:
            p.add_contact("voice", mayor_phone, "legislature")
        if mayor_image:
            p.image = mayor_image[0]
        yield p

        page = self.lxmlize(LISTING_URL, user_agent=BROWSER_USER_AGENT)
        # Links are like "Ward 1 - Steve Black".
        links = page.xpath(r'//a[re:test(normalize-space(), "^Ward \d+ [-–] ")]', namespaces=REGEXP_NAMESPACE)
        assert len(links), "No councillors found"
        seat_number = 0
        for link in links:
            url = urljoin(LISTING_URL, link.attrib["href"])
            district, name = re.split(r" [-–] ", " ".join(link.text_content().split()), maxsplit=1)
            role = "Councillor"
            if district == "Ward 5":
                seat_number += 1
                district = f"{district} (seat {seat_number})"

            ppage = self.lxmlize(url, user_agent=BROWSER_USER_AGENT)
            email = self.get_email(ppage, error=False)
            phone = self.get_phone(ppage.xpath("//main")[0], area_codes=[705], error=False)
            image = ppage.xpath('//img[contains(@src,"/City%20Hall/")]/@src')
            p = Person(primary_org="legislature", name=name, district=district, role=role)
            p.add_source(LISTING_URL)
            p.add_source(url)
            if email:
                p.add_contact("email", email)
            if phone:
                p.add_contact("voice", phone, "legislature")
            if image:
                p.image = image[0]
            yield p
