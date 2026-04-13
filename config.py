# ============================================================
# config.py
# ============================================================

# KOL list — them tu anh nguoi dung gui
KOLS = [
    # Crypto narrative / deep tech
    "VitalikButerin",
    "saylor",           # Michael Saylor
    "cz_binance",       # Changpeng Zhao
    "APompliano",       # Anthony Pompliano
    "CathieDWood",      # Cathie Wood
    "balajis",          # Balaji Srinivasan

    # Crypto news / alpha
    "AnsemWoW",         # Ansem
    "zachxbt",          # ZachXBT
    "AshCrypto7",       # Ash Crypto
    "TheLarkDavis",     # Lark Davis

    # Tech / startup / AI
    "levelsio",
    "arvidkahl",
    "bentossell",
    "naval",
    "paulg",

    # Elon (anh huong lon, loc ky)
    "elonmusk",
]

# Scan moi 60 giay
CHECK_INTERVAL = 60

# So tweet lay moi user moi lan scan
MAX_TWEETS_PER_USER = 3

# Keywords phu — de trong = de AI quyet dinh
# (AI filter da xu ly, khong can keyword thu cong)
KEYWORDS = []

# Diem tuong tac toi thieu (0 = tat)
MIN_SCORE = 0