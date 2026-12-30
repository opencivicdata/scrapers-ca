import re

from utils import CanadianPerson as Person
from utils import CanadianScraper

MAYOR_PAGE = "https://www.citywindsor.ca/mayor-and-council"
COUNCIL_PAGE = "https://www.citywindsor.ca/mayor-and-council/city-councillors"
DATA_URL = "https://www.citywindsor.ca/v1/Search/portal?searchText="
IMAGE_URL = "https://www.citywindsor.ca/profileimages/250"


class WindsorPersonScraper(CanadianScraper):
    def scrape(self):
        # The council page loads its members with this request.
        members = self.post(
            DATA_URL,
            json={
                "searchOptions": {
                    "includeTotalCount": True,
                    "filter": "EUMSearchSource eq 'user' and search.ismatch('8a56d84b-ba8b-4ca4-a16d-67d1734a00a2','MemberGroups')",
                    "size": 25,
                    "skip": 0,
                },
                "EUMSearchSources": ["user"],
                "Select": ["id", "Slug", "displayName", "HasImage", "department"],
                "OrderBy": ["department asc"],
            },
        ).json()["value"]
        assert len(members), "No councillors found"

        for member in members:
            member = member["document"]
            if member["department"] == "Mayor":
                role = "Mayor"
                district = "Windsor"
                url = MAYOR_PAGE
            else:
                role = "Councillor"
                district = re.sub(r" 0+", " ", member["department"])
                url = f"{COUNCIL_PAGE}/{member['Slug']}"

            page = self.lxmlize(url)

            p = Person(primary_org="legislature", name=member["displayName"], district=district, role=role)
            p.add_source(COUNCIL_PAGE)
            p.add_source(url)
            if member["HasImage"]:
                p.image = f"{IMAGE_URL}/{member['id']}.jpg"
            phone = self.get_phone(page.xpath('//*[text()[contains(., "Phone:")]]')[0], error=False)
            if phone:
                p.add_contact("voice", phone, "legislature")
            email = self.get_email(page, '//*[text()[contains(., "Email:")]]', error=False)
            if email:
                p.add_contact("email", email)
            yield p
