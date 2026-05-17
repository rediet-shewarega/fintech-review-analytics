"""Bank app metadata for Google Play scraping."""

from dataclasses import dataclass


@dataclass(frozen=True)
class BankApp:
    bank_code: str
    bank_name: str
    app_name: str
    package_id: str


BANK_APPS = [
    BankApp(
        bank_code="CBE",
        bank_name="Commercial Bank of Ethiopia",
        app_name="Commercial Bank of Ethiopia Mobile",
        package_id="com.combanketh.mobilebanking",
    ),
    BankApp(
        bank_code="BOA",
        bank_name="Bank of Abyssinia",
        app_name="BoA Mobile",
        package_id="com.boa.boaMobileBanking",
    ),
    BankApp(
        bank_code="DASHEN",
        bank_name="Dashen Bank",
        app_name="Dashen Bank",
        package_id="com.dashen.dashensuperapp",
    ),
]

MIN_REVIEWS_PER_BANK = 400
SOURCE = "Google Play"
SCRAPE_LANG = "en"
SCRAPE_COUNTRY = "us"  # broader review pool; 'et' often returns fewer rows
