"""Application constants."""

# Scraper defaults
DEFAULT_TIMEOUT = 30
DEFAULT_MAX_RETRIES = 3
DEFAULT_RETRY_BACKOFF = 2  # exponential backoff multiplier

# Request headers
DEFAULT_USER_AGENT = (
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
    "AppleWebKit/537.36 (KHTML, like Gecko) "
    "Chrome/91.0.4472.124 Safari/537.36"
)

# Rate limiting
DEFAULT_REQUEST_DELAY = 1.0  # seconds between requests to same domain
MAX_CONCURRENT_REQUESTS = 4

# Database
PAGE_SIZE_DEFAULT = 20
PAGE_SIZE_MAX = 100

# Cache expiration (seconds)
CACHE_EXPIRATION_DEFAULT = 300
CACHE_EXPIRATION_SEARCH_RESULTS = 600
CACHE_EXPIRATION_AUCTION = 180

# Deduplication confidence thresholds
DEDUP_EXACT_MATCH = 1.0
DEDUP_HIGH_CONFIDENCE = 0.9
DEDUP_MEDIUM_CONFIDENCE = 0.7
DEDUP_LOW_CONFIDENCE = 0.5

# Price tolerance for fuzzy matching (percentage)
PRICE_TOLERANCE_PERCENT = 5.0

# Brazilian states (for validation)
BRAZILIAN_STATES = [
    "AC", "AL", "AP", "AM", "BA", "CE", "DF", "ES", "GO", "MA",
    "MT", "MS", "MG", "PA", "PB", "PR", "PE", "PI", "RJ", "RN",
    "RS", "RO", "RR", "SC", "SP", "SE", "TO"
]

# Audit types
AUCTION_TYPE_JUDICIAL = "judicial"
AUCTION_TYPE_EXTRAJUDICIAL = "extrajudicial"

# Property types
PROPERTY_TYPE_RESIDENTIAL = "residential"
PROPERTY_TYPE_COMMERCIAL = "commercial"
PROPERTY_TYPE_INDUSTRIAL = "industrial"
PROPERTY_TYPE_LAND = "land"
PROPERTY_TYPE_MIXED = "mixed"

# Pagination defaults
DEFAULT_PAGE = 1
DEFAULT_LIMIT = 20
