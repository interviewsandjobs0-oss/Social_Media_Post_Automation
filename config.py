LINKEDIN_CREATORS = [
    {"name": "Andrew Ng",             "profile": "andrewyng",      "search_name": "Andrew Ng"},
    {"name": "Yann LeCun",            "profile": "yann-lecun",     "search_name": "Yann LeCun"},
    {"name": "Ethan Mollick",         "profile": "emollick",       "search_name": "Ethan Mollick"},
    {"name": "Allie Miller",          "profile": "alliekmiller",   "search_name": "Allie Miller AI"},
    {"name": "Santiago Valdarrama",   "profile": "svpino",         "search_name": "Santiago Valdarrama"},
    {"name": "Cassie Kozyrkov",       "profile": "kozyrkov",       "search_name": "Cassie Kozyrkov"},
    {"name": "Emad Mostaque",         "profile": "emostaque",      "search_name": "Emad Mostaque"},
    {"name": "Lior Slutzki",          "profile": "liorss",         "search_name": "Lior Slutzki AI"},
    {"name": "Arvind Krishna",        "profile": "arvindkrishna",  "search_name": "Arvind Krishna IBM"},
]

RESEARCH_MODEL = "claude-sonnet-4-6"
MASTER_MODEL = "claude-opus-4-6"

GEMINI_IMAGE_MODEL = "gemini-2.0-flash-preview-image-generation"

LOOKBACK_DAYS = 3
MAX_RESULTS_PER_CREATOR = 3
MAX_IMAGE_RETRIES = 2  # 1 initial + 2 retries = 3 total Gemini calls max

OUTPUT_IMAGES_DIR = "output/images"
OUTPUT_POSTS_DIR = "output/posts"
