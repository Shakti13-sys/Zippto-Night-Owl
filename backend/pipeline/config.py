"""Constants taken from the dataset documentation. Costs are NOT here: they are read from the files."""
from datetime import date, datetime, timedelta
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
RAW_ZIP = ROOT / "data" / "raw" / "zippto_night_owl_v1_1.zip"
RAW_ZIP_SHA256 = "51695f151f550dbf3268389acac242c2fae7973002977125c353b34df342946e"
DB_PATH = ROOT / "data" / "warehouse.duckdb"
REJECTS_CSV = ROOT / "data" / "audit" / "rejects.csv"

DATA_START = date(2026, 8, 3)                      # questions.md / README: 16 weeks from here
DATA_WEEKS = 16
DATA_END = DATA_START + timedelta(weeks=DATA_WEEKS, days=-1)   # 2026-11-22
LAUNCH = datetime(2026, 9, 28)                     # 00:00 IST
NIGHT_END_HOUR = 4                                 # night is 00:00 <= t < 04:00 IST
IST_OFFSET = timedelta(hours=5, minutes=30)

CITY_MAP = {
    "Bengaluru": "Bengaluru", "bengaluru ": "Bengaluru", "Bangalore": "Bengaluru", "BLR": "Bengaluru",
    "Mumbai": "Mumbai", "mumbai": "Mumbai", "Bombay": "Mumbai",
    "Gurugram": "Gurugram", "gurugram": "Gurugram", "Gurgaon": "Gurugram",
    "Hyderabad": "Hyderabad", "hyderabad ": "Hyderabad", "Hyd": "Hyderabad",
}
STATUSES = {"DELIVERED", "REFUNDED", "CANCELLED"}
ARMS = {"free_delivery", "control"}
ORDER_COLUMNS = ["order_id", "customer_id", "store_id", "rider_id", "city", "created_at", "source_system",
                 "status", "gmv", "discount", "delivery_fee", "promo_code", "promised_minutes",
                 "delivered_minutes", "is_test"]
TEST_PREFIX, TEST_CUSTOMER, REFUND_SUFFIX = "T", "C_TEST_QA", "-R"
