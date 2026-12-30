from pupa.scrape import Organization

from utils import CanadianJurisdiction


class Blainville(CanadianJurisdiction):
    classification = "legislature"
    division_id = "ocd-division/country:ca/csd:2473015"
    division_name = "Blainville"
    name = "Conseil municipal de Blainville"
    url = "https://blainville.ca"

    def get_organizations(self):
        organization = Organization(self.name, classification=self.classification)

        organization.add_post(role="Maire", label=self.division_name, division_id=self.division_id)
        for district_number in range(1, 13):
            organization.add_post(
                role="Conseiller",
                label=f"District {district_number}",
                # country-ca.csv has only 10 of the 12 districts.
                division_id=self.division_id,
            )

        yield organization
