from utils import CanadianPerson as Person
from utils import CanadianScraper

COUNCIL_PAGE = "https://www.brantford.ca/your-government/city-council/"
MAYOR_PAGE = "https://www.brantford.ca/your-government/city-council/office-of-the-mayor/"


class BrantfordPersonScraper(CanadianScraper):
    def scrape(self):
        url = self.lxmlize(MAYOR_PAGE).xpath('//a[contains(@href, "/about-mayor-")]/@href')[0]
        page = self.lxmlize(url)
        name = page.xpath("normalize-space(//h1)").removeprefix("About Mayor ")
        p = Person(primary_org="legislature", name=name, district="Brantford", role="Mayor")
        p.add_source(MAYOR_PAGE)
        p.add_source(url)
        image = page.xpath('//img[contains(@src, "/mayor")]/@src')
        if image:
            p.image = image[0]
        yield p

        page = self.lxmlize(COUNCIL_PAGE)
        wards = page.xpath('//h3[starts-with(normalize-space(), "Ward ")]')
        assert len(wards), "No councillors found"

        for ward in wards:
            ward_name = ward.xpath("normalize-space()")
            councillors = ward.xpath(
                './following::div[contains(@class, "accordion")][1]//a[contains(@href, "#collapse_")]'
            )
            for seat_number, link in enumerate(councillors, 1):
                p = Person(
                    primary_org="legislature",
                    name=link.xpath("normalize-space()"),
                    district=f"{ward_name} (seat {seat_number})",
                    role="Councillor",
                )
                p.add_source(COUNCIL_PAGE)

                content = page.get_element_by_id(link.attrib["aria-controls"])
                phone = self.get_phone(content, error=False)
                if phone:
                    p.add_contact("voice", phone, "legislature")
                email = self.get_email(content, error=False)
                if email:
                    p.add_contact("email", email)
                image = content.xpath(".//img/@src")
                if image:
                    p.image = image[0]
                yield p
