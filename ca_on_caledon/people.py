import re

from utils import CanadianPerson as Person
from utils import CanadianScraper

COUNCIL_PAGE = "https://www.caledon.ca/en/government/mayor-and-council"


class CaledonPersonScraper(CanadianScraper):
    def scrape(self):
        page = self.lxmlize(COUNCIL_PAGE)
        councillors = page.xpath('//div[@class="advanced-container"]/div[@class="advanced-column"]')
          
        assert len(councillors), "No councillors found"
        print("TESTTTT councillors found " + str(len(councillors)))
      
        for councillor in councillors:
            if (not councillor.xpath("./p[@class='text-align-center']")):
                continue
            print("TESTTTT councillor found " + councillor.xpath("./p[@class='text-align-center']")[0].text_content())
            try:
                district, role_name = re.split(r"(?<=\d)\s(?!.*\d)", councillor.xpath("./p[@class='text-align-center']")[0].text_content())
                print(f"TESTTTT {district} - {role_name}")
                if "Regional" in role_name:
                    role = "Regional Councillor"
                    name = role_name.replace("Regional Councillor ", "")
                else:
                    role = "Councillor"
                    name = role_name.replace("Councillor ", "")
            except ValueError:  # Mayor
                name = councillor.xpath("./p[@class='text-align-center']")[0].text_content().replace("Mayor ", "")
                district = "Caledon"
                role = "Mayor"

            url = councillor.xpath(".//@href")[0]
            print(f"TESTTTT {name} ({district}) at {url}")
            
            page = self.lxmlize(url)
            image = councillor.xpath(".//@src")[0]

            # # phone numbers populated by JS request
            # contact_num = page.xpath('//div[@class="cu-card-body"]/p')[0].replace("contactEntry_", "")
            # contact_data = self.get(
            #     f"https://www.caledon.ca//Modules/Contact/services/GetContactHTML.ashx?isMobile=false&param={contact_num}&lang=en"
            # ).text
            # voice = re.findall(r"(?<=tel://)\d+(?=\">)", contact_data)

            

            district = district.replace("\xa0", " ")
            if "&" in district:  # Councillor for multiple wards
                wards = re.findall(r"\d", district)
                for ward_num in wards:
                    p = Person(primary_org="legislature", name=name, district=f"Ward {ward_num}", role=role)
                    # if voice:
                    #     p.add_contact("voice", voice[0], "legislature")
                    p.image = image
                    p.add_source(COUNCIL_PAGE)
                    p.add_source(url)

                    yield p
            else:
                p = Person(primary_org="legislature", name=name, district=district, role=role)
                p.add_source(COUNCIL_PAGE)
                p.add_source(url)
                # if voice:
                #     p.add_contact("voice", voice[0], "legislature")
                p.image = image

                yield p
