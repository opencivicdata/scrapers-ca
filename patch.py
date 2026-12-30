from copy import deepcopy

import pupa.scrape.base
import regex as re
from jsonschema import ValidationError
from jsonschema.validators import extend
from pupa.scrape.schemas.common import contact_details as _contact_details
from pupa.scrape.schemas.common import links as _links
from pupa.scrape.schemas.common import sources as _sources
from pupa.scrape.schemas.membership import schema as membership_schema
from pupa.scrape.schemas.organization import schema as organization_schema
from pupa.scrape.schemas.person import schema as person_schema

# contact_details[].type must not be blank.
_contact_details["items"]["properties"]["type"]["minLength"] = 1
# Override CONTACT_TYPES in https://github.com/opencivicdata/python-opencivicdata-django/blob/master/opencivicdata/common.py
_contact_details["items"]["properties"]["type"]["enum"] = [
    "address",
    "cell",
    "email",
    "fax",
    "voice",
]
# contact_details[].value must not be blank.
_contact_details["items"]["properties"]["value"]["minLength"] = 1
# Validate the format of contact_details[].value if contact_details[].type is an email address or telephone number.
_contact_details["items"]["conditionalPattern"] = [
    (
        "value",
        r"\A([A-Za-z0-9._\'+-]+)@(?:[A-Za-z0-9-]+\.)+[A-Za-z]{2,}\Z",
        lambda x: x["type"] == "email",
    ),  # accounts for + in email addresses
    (
        "value",
        r"\A1 \d{3} \d{3}-\d{4}(?: x\d+)?\Z",
        lambda x: x["type"] in ("text", "voice", "fax", "cell", "video", "pager"),
    ),
]
# Validate the format of contact_details[].note.
_contact_details["items"]["properties"]["note"]["pattern"] = (
    r"\A(?:constituency|legislature|office|residence|)(?: \(\d\))?\Z"
)
# contact_details[] must not include unexpected properties.
_contact_details["items"]["additionalProperties"] = False

# links[].url must not be blank.
_links["items"]["properties"]["url"]["minLength"] = 1
# Validate the format of links[].url, instead of using pupa's "uri" format, which disallows spaces.
del _links["items"]["properties"]["url"]["format"]
_links["items"]["properties"]["url"]["pattern"] = r"\A(?:ftp|https?)://"
# links[] must not include unexpected properties.
_links["items"]["additionalProperties"] = False

# sources[].url must not be blank.
_sources["items"]["properties"]["url"]["minLength"] = 1
# Validate the format of sources[].url, instead of using pupa's "uri" format, which disallows spaces.
del _sources["items"]["properties"]["url"]["format"]
_sources["items"]["properties"]["url"]["pattern"] = r"\A(?:ftp|https?)://"
# sources[] must not include unexpected properties.
_sources["items"]["additionalProperties"] = False

# We must copy the subschema for each model.
membership_contact_details = deepcopy(_contact_details)
membership_links = deepcopy(_links)
organization_contact_details = deepcopy(_contact_details)
organization_links = deepcopy(_links)
person_contact_details = deepcopy(_contact_details)
person_links = deepcopy(_links)

social_re = re.compile(
    r"(?:facebook|fb|instagram|linkedin|twitter|youtube)\.com|conservative\.ca"
)  # special case: ca_candidates
facebook_re = re.compile(r"facebook\.com")
instagram_re = re.compile(r"instagram\.com")
linkedin_re = re.compile(r"linkedin\.com")
twitter_re = re.compile(r"twitter\.com")
youtube_re = re.compile(r"youtube\.com")

matchers = [
    (0, lambda x: x["type"] == "email" and x["note"] != "", "Membership has email with non-empty note"),
    (0, lambda x: x["type"] != "email" and x["note"] == "", "Membership has non-email with empty note"),
    (1, lambda x: x["type"] == "email", "Membership has many emails"),
]

matchers.extend(
    (
        1,
        lambda x, type=type, note=note: x["type"] == type and x["note"] == note,
        "Membership has contact_details with same type and note",
    )
    for type in ("address", "cell", "fax", "voice")
    for note in ("constituency", "legislature", "office", "residence")
)

# A membership should not have notes on emails, should have notes on non-emails,
# should have at most one email, and should, in most cases, have at most one of
# each combination of type and note.
membership_contact_details["maxMatchingItems"] = matchers
# A membership should not have links.
membership_links["maxItems"] = 0
# An organization should not have contact details.
organization_contact_details["maxItems"] = 0
# An organization should not have links.
organization_links["maxItems"] = 0
# A person should not have contact details.
person_contact_details["maxItems"] = 0
# A person should only have a link note for the canonical website.
person_links["items"]["properties"]["note"]["enum"] = ["", "web site"]
# A person should have, in most cases, at most one non-social media link, and
# should have at most one link per social media website.
person_links["maxMatchingItems"] = [
    (1, lambda x: not social_re.search(x["url"]), "Person has many non-social media links"),
    (1, lambda x: facebook_re.search(x["url"]), "Person has many facebook.com links"),
    (1, lambda x: instagram_re.search(x["url"]), "Person has many instagram.com links"),
    (1, lambda x: linkedin_re.search(x["url"]), "Person has many linkedin.com links"),
    (1, lambda x: twitter_re.search(x["url"]), "Person has many twitter.com links"),
    (1, lambda x: youtube_re.search(x["url"]), "Person has many youtube.com links"),
]

# memberships[].role must not be blank.
membership_schema["properties"]["role"]["minLength"] = 1
membership_schema["properties"]["contact_details"] = membership_contact_details
membership_schema["properties"]["links"] = membership_links

organization_schema["properties"]["contact_details"] = organization_contact_details
organization_schema["properties"]["links"] = organization_links

# Match initials, all-caps, short words, parenthesized nickname, and regular names.
name_fragment = (
    r"(?:"
    r"(?:\p{Lu}\.)+|"
    r"\p{Lu}+|"
    r"(?:Jr|Rev|Sr|St)\.|"
    r"da|de|den|der|la|van|von|"
    r'[("](?:\p{Lu}+|\p{Lu}\p{Ll}*(?:-\p{Lu}\p{Ll}*)*)[)"]|'
    r"(?:D'|d'|De|de|Des|Di|Du|L'|La|Le|Mac|Mc|O'|San|St\.|Van|Vander?|van|vanden)?\p{Lu}\p{Ll}+|"
    r"\p{Lu}\p{Ll}+Anne?|Marie\p{Lu}\p{Ll}+|"
    # Inuktitut syllabics
    r"[ᐁᐃᐄᐅᐆᐊᐋᐯᐱᐲᐳᐴᐸᐹᑉᑊᑌᑎᑏᑐᑑᑕᑖᑦᑫᑭᑮᑯᑰᑲᑳᒃᒉᒋᒌᒍᒎᒐᒑᒡᒣᒥᒦᒧᒨᒪᒫᒻᓀᓂᓃᓄᓅᓇᓈᓐᓓᓕᓖᓗᓘᓚᓛᓪᓭᓯᓰᓱᓲᓴᓵᔅᔦᔨᔩᔪᔫᔭᔮᔾᕂᕆᕇᕈᕉ"
    r"ᕋᕌᕐᕓᕕᕖᕗᕘᕙᕚᕝᕴᕵᕶᕷᕸᕹᕺᕻᕼᕿᖀᖁᖂᖃᖄᖅᖏᖐᖑᖒᖓᖔᖕᖖᖠᖡᖢᖣᖤᖥᖦᖨᖩᖪᖫᖬᖭᖮᖯᙯᙰᙱᙲᙳᙴᙵᙶ𑪰𑪱𑪲𑪳𑪴𑪵𑪶𑪷𑪸𑪹𑪺𑪻]+|"
    # Apostrophes
    r"Á'a:líya|A'aliya|Ch'ng|Prud'homme|Qwulti'stunaat|Ya'ara|"
    # Miscellaneous
    r"D!ONNE|ChiefCalf|IsaBelle"
    r")"
)

# Name components can be joined by apostrophes, hyphens or spaces.
person_schema["properties"]["name"]["pattern"] = re.compile(
    r"\A"
    r"(?!(?:Chair|Commissioner|Conseiller|Councillor|Deputy|Dr|M|Maire|Mayor|Miss|Mme|Mr|Mrs|Ms|Regional|Warden)\b)"
    r"(?:" + name_fragment + r"(?:'|-| - | )"
    r")+" + name_fragment + r"\Z"
)
person_schema["properties"]["gender"]["enum"] = ["male", "female", ""]
# @note https://github.com/opennorth/represent-canada-images checks whether an
# image resolves. Testing URLs here would slow down scraping.
del person_schema["properties"]["image"]["format"]
person_schema["properties"]["image"]["pattern"] = r"\A(?:(?:ftp|https?)://|\Z)"
person_schema["properties"]["contact_details"] = person_contact_details
person_schema["properties"]["links"] = person_links
# district is used to disambiguate people within a jurisdiction.
person_schema["properties"]["district"] = {"type": "string", "minLength": 1}

organization_schema["properties"]["classification"]["enum"] += ["government"]


def validate_pattern(validator, pattern, instance, schema):
    """Support patterns compiled by the regex package."""
    if validator.is_type(instance, "string") and not re.search(pattern, instance):
        yield ValidationError(f"{instance!r} does not match {pattern!r}")


def validate_conditional_pattern(validator, conditions, instance, schema):
    """Validate the pattern of an object's property, if the object matches a condition."""
    if validator.is_type(instance, "object"):
        for key, pattern, method in conditions:
            value = instance.get(key)
            if validator.is_type(value, "string") and method(instance) and not re.search(pattern, value):
                yield ValidationError(f"{value!r} does not match {pattern!r}", path=[key])


def validate_max_matching_items(validator, matchers, instance, schema):
    """Validate the number of items that match each condition."""
    if validator.is_type(instance, "array"):
        for length, method, message in matchers:
            if sum(1 for item in instance if method(item)) > length:
                yield ValidationError(f"{message}: {instance!r}")


# BaseModel.validate() extends the Draft3Validator in its module's namespace.
pupa.scrape.base.Draft3Validator = extend(
    pupa.scrape.base.Draft3Validator,
    validators={
        "pattern": validate_pattern,
        "conditionalPattern": validate_conditional_pattern,
        "maxMatchingItems": validate_max_matching_items,
    },
)
