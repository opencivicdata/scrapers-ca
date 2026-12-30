from pupa.scrape import Organization

from utils import CanadianJurisdiction


class Wilmot(CanadianJurisdiction):
    classification = "legislature"
    division_id = "ocd-division/country:ca/csd:3530020"
    division_name = "Wilmot"
    name = "Wilmot Township Council"
    url = "http://www.wilmot.ca"

    def get_organizations(self):
        organization = Organization(self.name, classification=self.classification)

        organization.add_post(role="Mayor", label=self.division_name, division_id=self.division_id)
        for label in ("Ward 1", "Ward 2", "Ward 3", "Ward 4 (seat 1)", "Ward 4 (seat 2)"):
            organization.add_post(
                role="Councillor",
                label=label,
                division_id=f"{self.division_id}/ward:{label.split()[1]}",
            )

        yield organization
