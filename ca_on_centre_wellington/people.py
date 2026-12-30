from utils import CanadianPerson as Person
from utils import CanadianScraper

COUNCIL_PAGE = "https://www.centrewellington.ca/township-services/mayor-and-council/"


class CentreWellingtonPersonScraper(CanadianScraper):
    def scrape(self):
        page = self.lxmlize(COUNCIL_PAGE)

        mayor = page.xpath('//p/a[starts-with(normalize-space(), "Mayor ")][contains(@href, "/mayor-and-council/")]')
        assert len(mayor), "No mayor found"
        yield self.make_person(mayor[0], "Centre Wellington")

        councillors = page.xpath(
            '//h1[starts-with(normalize-space(), "Ward ")]/following-sibling::p[1]'
            '/a[starts-with(normalize-space(), "Councillor ")]'
        )
        assert len(councillors), "No councillors found"
        for councillor in councillors:
            yield self.make_person(councillor, councillor.xpath("normalize-space(../preceding-sibling::h1[1])"))

    def make_person(self, link, district):
        role, name = link.text_content().strip().split(" ", 1)
        url = link.attrib["href"]

        p = Person(primary_org="legislature", name=name, district=district, role=role)
        p.add_source(COUNCIL_PAGE)
        p.add_source(url)

        image = self.lxmlize(url).xpath('//div[contains(@class, "umb-grid")]//img/@src')
        if image:
            p.image = image[0]

        return p
