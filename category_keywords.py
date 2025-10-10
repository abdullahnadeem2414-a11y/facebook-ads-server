"""
Enhanced category keywords for ad classification
Contains comprehensive keyword lists for 16 categories
"""

CATEGORY_KEYWORDS = {
    "Electronics": [
        # Devices
        "phone", "smartphone", "mobile", "iphone", "android", "samsung", "xiaomi", "oneplus", "oppo", "vivo", "realme",
        "laptop", "notebook", "macbook", "computer", "pc", "desktop", "gaming pc", "workstation",
        "tablet", "ipad", "galaxy tab", "kindle", "e-reader",
        # Accessories
        "headphone", "earphone", "airpods", "earbuds", "speaker", "bluetooth", "wireless",
        "charger", "cable", "adapter", "powerbank", "battery", "usb", "charging",
        "smartwatch", "watch", "fitness tracker", "wearable", "band",
        # Tech
        "gadget", "tech", "technology", "electronic", "device", "smart", "digital", "iot",
        "camera", "dslr", "gopro", "drone", "gaming", "console", "playstation", "xbox", "nintendo",
        "tv", "television", "monitor", "display", "screen", "led", "oled", "4k", "8k",
        "router", "wifi", "networking", "printer", "scanner", "projector", "home theater"
    ],
    
    "Fashion": [
        # Clothing
        "clothing", "clothes", "apparel", "wear", "fashion", "style", "trendy", "outfit", "collection",
        "dress", "gown", "frock", "kurti", "saree", "lehenga", "salwar", "kameez",
        "shirt", "t-shirt", "tee", "top", "blouse", "tunic", "tank top",
        "pants", "jeans", "trouser", "shorts", "skirt", "legging", "jegging", "palazzo",
        "jacket", "coat", "blazer", "sweater", "hoodie", "cardigan", "shrug",
        "suit", "formal", "casual", "ethnic", "western", "traditional", "modern",
        "innerwear", "underwear", "lingerie", "bra", "panty", "boxer", "brief",
        # Footwear
        "shoes", "sneakers", "boots", "sandals", "heels", "flats", "slippers", "footwear", "flip-flops", "loafers",
        # Accessories
        "bag", "handbag", "purse", "wallet", "backpack", "luggage", "suitcase", "duffle",
        "jewelry", "jewellery", "necklace", "earring", "bracelet", "ring", "anklet",
        "watch", "sunglasses", "belt", "scarf", "stole", "hat", "cap", "tie", "bow tie",
        # Brands
        "nike", "adidas", "puma", "zara", "h&m", "gucci", "prada", "louis vuitton", "chanel", "dior"
    ],
    
    "Food & Beverage": [
        # Food
        "food", "meal", "dish", "cuisine", "recipe", "cooking", "delicious", "tasty", "yummy",
        "restaurant", "cafe", "bistro", "diner", "eatery", "bar", "pub", "lounge", "dhaba",
        "pizza", "burger", "pasta", "sushi", "chicken", "biryani", "curry", "dal", "roti", "naan",
        "breakfast", "lunch", "dinner", "snack", "appetizer", "dessert", "cake", "pastry", "bakery",
        "delivery", "takeaway", "order", "menu", "chef", "homemade", "fresh", "organic",
        "veg", "non-veg", "vegetarian", "vegan", "halal", "jain",
        # Beverage
        "drink", "beverage", "coffee", "tea", "chai", "juice", "smoothie", "shake", "milkshake",
        "water", "soda", "cola", "pepsi", "beer", "wine", "alcohol", "cocktail", "mocktail",
        # Services
        "dine", "eat", "feast", "catering", "buffet", "reservation", "dining", "table booking"
    ],
    
    "Health & Beauty": [
        # Health
        "health", "healthcare", "medical", "medicine", "wellness", "healthy", "wellbeing",
        "fitness", "gym", "workout", "exercise", "yoga", "diet", "nutrition", "nutritionist",
        "weight loss", "weight gain", "fat loss", "supplement", "vitamin", "protein", "immunity", "boost",
        "doctor", "physician", "clinic", "hospital", "pharmacy", "chemist", "drugstore",
        "treatment", "therapy", "physiotherapy", "ayurveda", "homeopathy", "naturopathy",
        # Beauty
        "beauty", "skincare", "skin care", "facial", "glow", "fairness", "whitening", "brightening",
        "makeup", "cosmetic", "lipstick", "foundation", "mascara", "eyeliner", "kajal", "bindi",
        "haircare", "hair", "shampoo", "conditioner", "hair oil", "serum", "salon", "parlor",
        "cream", "lotion", "gel", "serum", "moisturizer", "cleanser", "toner", "scrub", "mask",
        "spa", "massage", "manicure", "pedicure", "grooming", "waxing", "threading", "bleach",
        "anti-aging", "wrinkle", "acne", "pimple", "dark spots", "tan removal",
        # Brands
        "lakme", "loreal", "maybelline", "nivea", "himalaya", "dove", "olay", "garnier", "ponds"
    ],
    
    "Automotive": [
        # Vehicles
        "car", "auto", "vehicle", "automobile", "motor", "automotive",
        "bike", "motorcycle", "scooter", "bicycle", "cycle", "two-wheeler",
        "truck", "van", "suv", "sedan", "hatchback", "jeep", "pickup", "coupe", "convertible",
        "bus", "taxi", "cab", "uber", "ola", "careem", "rapido", "ride",
        "new", "used", "second hand", "pre-owned", "certified",
        # Services
        "driving", "drive", "ride", "transport", "parking", "valet",
        "service", "repair", "maintenance", "garage", "mechanic", "workshop", "spare parts",
        "insurance", "loan", "emi", "financing", "down payment", "lease",
        "wash", "car wash", "detailing", "polish", "paint",
        # Parts
        "tire", "tyre", "wheel", "alloy", "engine", "battery", "oil", "parts", "accessories",
        "seat cover", "mat", "perfume", "dashcam", "gps", "music system",
        # Brands
        "honda", "toyota", "maruti", "hyundai", "mahindra", "tata", "bmw", "mercedes", "audi", "tesla", "ford"
    ],
    
    "Real Estate": [
        # Property
        "house", "home", "property", "real estate", "realty", "builder", "construction",
        "apartment", "flat", "villa", "bungalow", "penthouse", "duplex", "triplex",
        "office", "shop", "showroom", "warehouse", "commercial", "residential", "retail",
        "land", "plot", "farm", "farmhouse", "agricultural", "industrial",
        # Actions
        "buy", "sell", "rent", "lease", "purchase", "invest", "investment", "resale",
        "booking", "available", "ready to move", "possession", "under construction", "pre-launch",
        # Features
        "bhk", "1bhk", "2bhk", "3bhk", "bedroom", "bathroom", "hall", "kitchen", "balcony", "parking",
        "furnished", "unfurnished", "semi-furnished", "modular", "spacious", "ventilated",
        "luxury", "affordable", "premium", "budget", "economical", "high-rise", "low-rise",
        "gated", "society", "community", "amenities", "club", "pool", "gym", "garden", "park",
        # Location
        "location", "prime", "central", "suburb", "highway", "metro", "station", "airport",
        # Services
        "developer", "broker", "agent", "consultant", "mortgage", "loan", "rera", "approved"
    ],
    
    "Education": [
        # Learning
        "education", "learn", "learning", "study", "student", "teaching", "teacher", "tutor",
        "course", "class", "training", "tutorial", "lesson", "program", "workshop", "seminar",
        "online", "offline", "e-learning", "digital", "virtual", "zoom", "live", "recorded",
        # Institutions
        "school", "college", "university", "institute", "academy", "coaching", "tuition", "classes",
        "kindergarten", "playschool", "preschool", "nursery", "montessori",
        "cbse", "icse", "state board", "igcse", "ib",
        # Subjects
        "math", "mathematics", "science", "physics", "chemistry", "biology", "english", "hindi",
        "coding", "programming", "python", "java", "web development", "app development",
        "language", "spoken english", "ielts", "toefl", "german", "french", "spanish",
        "music", "dance", "art", "drawing", "painting", "craft", "singing", "guitar", "piano",
        "competitive", "exam", "test", "preparation", "jee", "neet", "cat", "gate", "upsc", "ssc",
        # Degrees
        "degree", "diploma", "certificate", "mba", "engineering", "medical", "btech", "mtech", "bca", "mca",
        "bachelor", "master", "phd", "doctorate", "undergraduate", "postgraduate",
        # Services
        "admission", "enroll", "register", "scholarship", "fees", "discount", "counseling", "placement"
    ],
    
    "Travel": [
        # Travel
        "travel", "trip", "tour", "journey", "vacation", "holiday", "getaway", "escape",
        "tourism", "tourist", "explore", "discover", "adventure", "trekking", "hiking", "camping",
        "honeymoon", "family trip", "solo", "group", "backpacking",
        # Accommodation
        "hotel", "resort", "hostel", "homestay", "guest house", "lodge", "inn",
        "airbnb", "oyo", "treebo", "fab hotels", "booking", "reservation",
        "stay", "accommodation", "room", "suite", "deluxe", "luxury", "budget",
        # Transport
        "flight", "airline", "airport", "ticket", "booking", "cheap flights", "air travel",
        "train", "railway", "irctc", "tatkal", "rail", "express", "metro",
        "bus", "volvo", "sleeper", "redbus", "ferry", "cruise", "ship", "yacht",
        "rental", "car rental", "bike rental", "self drive", "cab", "taxi",
        # Places
        "destination", "place", "location", "beach", "mountain", "hill station", "island", "lake",
        "domestic", "international", "abroad", "overseas", "foreign", "exotic",
        "goa", "kashmir", "manali", "shimla", "kerala", "rajasthan", "jaipur", "udaipur",
        "dubai", "thailand", "singapore", "bali", "maldives", "paris", "london",
        # Services
        "package", "deal", "discount", "offer", "itinerary", "guide", "visa", "passport", "insurance"
    ],
    
    "Entertainment": [
        # Media
        "movie", "film", "cinema", "theatre", "multiplex", "show", "screening",
        "series", "web series", "episode", "season", "binge", "watch",
        "music", "song", "album", "artist", "singer", "band", "concert", "live", "performance", "gig",
        "game", "gaming", "video game", "esport", "play", "stream", "streaming", "twitch",
        # Events
        "event", "entertainment", "ticket", "booking", "seats", "bookmyshow", "paytm insider",
        "party", "celebration", "festival", "carnival", "fair", "exhibition", "expo",
        "comedy", "stand-up", "comic", "laugh", "humor", "drama", "theatre", "play", "act",
        "magic", "show", "performance", "dance", "musical", "orchestra",
        # Platforms
        "netflix", "amazon prime", "hotstar", "disney", "zee5", "sony liv", "voot", "mx player",
        "youtube", "spotify", "gaana", "jiosaavn", "apple music", "wynk",
        "ott", "app", "subscription", "premium", "annual", "monthly",
        # Activities
        "fun", "enjoy", "exciting", "thrilling", "amazing", "awesome", "watch", "listen", "play"
    ],
    
    "Sports": [
        # Sports
        "sport", "sports", "game", "match", "tournament", "championship", "league", "cup",
        "cricket", "ipl", "t20", "odi", "test", "bat", "ball", "wicket", "bowling", "batting",
        "football", "soccer", "fifa", "premier league", "goal", "penalty", "striker",
        "basketball", "nba", "dunk", "court", "tennis", "wimbledon", "racket", "badminton",
        "hockey", "kabaddi", "pro kabaddi", "volleyball", "baseball", "golf", "formula 1", "f1",
        # Fitness
        "fitness", "fit", "gym", "workout", "exercise", "training", "crossfit", "bodybuilding",
        "yoga", "pilates", "zumba", "aerobics", "cardio", "strength", "muscle", "abs", "biceps",
        "running", "jogging", "marathon", "cycling", "swimming", "boxing", "martial arts", "karate", "judo",
        "weight training", "weight loss", "fat loss", "bulking", "cutting", "shred",
        # Equipment
        "equipment", "gear", "sportswear", "jersey", "kit", "uniform", "tracksuit",
        "dumbbell", "barbell", "weights", "treadmill", "cycle", "elliptical", "mat", "gloves",
        "protein", "supplement", "whey", "mass gainer", "creatine", "pre-workout", "bcaa",
        # Health
        "athletic", "athlete", "coach", "trainer", "personal trainer", "health", "performance", "stamina"
    ],
    
    "Home & Garden": [
        # Furniture
        "furniture", "sofa", "couch", "chair", "recliner", "bean bag", "table", "dining table",
        "bed", "mattress", "king size", "queen size", "pillow", "bedsheet", "blanket",
        "wardrobe", "almirah", "cabinet", "shelf", "rack", "storage", "desk", "study table",
        "wooden", "metal", "plastic", "glass", "modular", "custom", "handmade",
        # Rooms
        "home", "house", "living room", "bedroom", "kids room", "kitchen", "bathroom", "toilet",
        "dining", "hall", "office", "study", "balcony", "terrace", "patio", "veranda",
        # Decor
        "decor", "decoration", "interior", "design", "designer", "makeover", "renovation",
        "curtain", "blind", "drape", "cushion", "pillow", "throw", "rug", "carpet", "mat",
        "lamp", "chandelier", "light", "lighting", "led", "bulb", "fixture", "pendant",
        "wall art", "painting", "poster", "frame", "mirror", "clock", "showpiece",
        "vase", "planter", "pot", "plant", "flower", "artificial", "fake", "real",
        # Kitchen
        "kitchen", "appliance", "cookware", "utensil", "dishes", "plates", "bowls", "spoons",
        "mixer", "grinder", "blender", "juicer", "pressure cooker", "microwave", "oven", "toaster",
        "refrigerator", "fridge", "dishwasher", "chimney", "stove", "gas", "induction",
        "non-stick", "steel", "copper", "ceramic", "glass",
        # Garden
        "garden", "gardening", "plant", "tree", "flower", "seed", "fertilizer", "soil",
        "pot", "planter", "outdoor", "lawn", "grass", "mower", "hose", "sprinkler",
        # Home improvement
        "renovation", "remodel", "repair", "fix", "install", "painting", "plumbing", "electrical",
        "cleaning", "maintenance", "pest control", "waterproofing", "tiles", "flooring"
    ],
    
    "Baby & Kids": [
        # Baby
        "baby", "infant", "newborn", "toddler", "child", "kids", "children", "little one",
        "mom", "mother", "mommy", "mummy", "parenting", "pregnancy", "maternity", "expecting",
        "dad", "father", "parent", "family",
        # Products
        "diaper", "nappy", "wipes", "powder", "lotion", "cream", "oil", "soap", "shampoo",
        "bottle", "feeder", "nipple", "pacifier", "teether", "formula", "milk", "food",
        "stroller", "pram", "buggy", "pushchair", "car seat", "carrier", "sling", "wrap",
        "crib", "cradle", "bassinet", "cot", "bed", "mattress", "mosquito net",
        "clothes", "dress", "romper", "onesie", "bodysuit", "shoes", "socks", "mittens", "cap",
        "bibs", "towel", "blanket", "swaddle", "bedding",
        # Toys
        "toy", "toys", "game", "play", "playtime", "activity", "educational",
        "doll", "barbie", "puzzle", "blocks", "lego", "building", "construction",
        "stuffed", "plush", "teddy", "bear", "soft toy", "rattle", "musical",
        "ball", "car", "truck", "train", "action figure", "board game",
        # Services
        "daycare", "creche", "preschool", "playschool", "kindergarten", "school", "nursery",
        "babysitter", "nanny", "caretaker", "ayah",
        # Health
        "pediatric", "pediatrician", "doctor", "vaccination", "vaccine", "immunization",
        "health", "care", "safety", "baby proof", "monitor", "thermometer"
    ],
    
    "Pet Supplies": [
        # Pets
        "pet", "pets", "animal", "companion", "furry", "paw",
        "dog", "puppy", "canine", "doggy", "pup", "pooch", "labrador", "beagle", "pug", "husky",
        "cat", "kitten", "feline", "kitty", "persian", "siamese",
        "bird", "parrot", "budgie", "cockatiel", "lovebird", "cage", "aviary",
        "fish", "goldfish", "aquarium", "tank", "filter", "pump",
        "hamster", "guinea pig", "rabbit", "bunny", "turtle", "reptile",
        # Food
        "pet food", "dog food", "cat food", "puppy food", "kitten food",
        "treats", "snacks", "chew", "bone", "biscuit", "jerky",
        "nutrition", "diet", "feeding", "bowl", "feeder", "dispenser",
        "dry food", "wet food", "grain free", "organic", "natural",
        # Products
        "collar", "leash", "harness", "chain", "rope", "muzzle", "id tag",
        "cage", "kennel", "crate", "house", "bed", "cushion", "mat",
        "toy", "toys", "ball", "rope toy", "squeaky", "interactive", "puzzle",
        "grooming", "brush", "comb", "shampoo", "conditioner", "soap", "clipper", "nail cutter",
        "litter", "litter box", "sand", "scoop", "poop bag", "waste bag",
        "carrier", "travel", "bag", "backpack",
        # Services
        "vet", "veterinary", "clinic", "hospital", "doctor", "checkup",
        "grooming", "salon", "spa", "bath", "haircut", "styling",
        "training", "obedience", "behavior", "trainer",
        "adoption", "rescue", "shelter", "breed", "breeder", "pedigree",
        "boarding", "daycare", "hotel", "sitting", "walker",
        # Health
        "health", "care", "medicine", "tablet", "syrup", "vaccination", "vaccine",
        "treatment", "flea", "tick", "worm", "deworming", "supplement", "vitamin"
    ],
    
    "Finance & Insurance": [
        "bank", "banking", "account", "savings", "deposit", "fd", "fixed deposit", "recurring",
        "loan", "personal loan", "home loan", "car loan", "education loan", "business loan",
        "credit", "credit card", "debit card", "card", "visa", "mastercard", "rupay",
        "finance", "financial", "money", "cash", "payment", "transaction", "transfer",
        "insurance", "policy", "premium", "claim", "coverage", "life insurance", "health insurance",
        "investment", "invest", "mutual fund", "sip", "stock", "share", "equity", "trading",
        "forex", "cryptocurrency", "bitcoin", "nft", "wallet", "paytm", "phonepe", "gpay",
        "tax", "income tax", "gst", "return", "refund", "deduction", "exemption",
        "emi", "interest", "rate", "apr", "annual", "monthly", "tenure", "repayment"
    ],
    
    "Jewelry & Watches": [
        "jewelry", "jewellery", "ornament", "gold", "silver", "diamond", "platinum", "gemstone",
        "necklace", "chain", "pendant", "locket", "mangalsutra", "haar",
        "earring", "jhumka", "stud", "hoop", "danglers", "tops",
        "ring", "engagement ring", "wedding ring", "band", "solitaire",
        "bracelet", "bangle", "kada", "kara", "anklet", "payal", "chain",
        "nose pin", "nath", "tikka", "maang tikka", "bindi", "kamarbandh",
        "set", "bridal", "wedding", "engagement", "party", "daily wear", "ethnic", "designer",
        "watch", "watches", "wristwatch", "timepiece", "luxury watch", "smartwatch", "fitness watch",
        "rolex", "omega", "seiko", "casio", "fossil", "titan", "fastrack",
        "accessories", "cufflinks", "brooch", "pin"
    ],
    
    "Books & Media": [
        "book", "books", "novel", "fiction", "non-fiction", "biography", "autobiography",
        "ebook", "e-book", "kindle", "pdf", "digital", "audiobook", "audio book",
        "reading", "read", "reader", "literature", "writing", "author", "writer",
        "bestseller", "best seller", "top rated", "popular", "classic",
        "textbook", "reference", "academic", "educational", "study", "guide",
        "self-help", "motivational", "inspirational", "business", "finance", "success",
        "romance", "thriller", "mystery", "horror", "sci-fi", "fantasy", "adventure",
        "magazine", "newspaper", "journal", "publication", "article", "subscription",
        "library", "bookstore", "book shop", "amazon", "flipkart",
        "comic", "graphic novel", "manga", "children", "kids", "story"
    ],
    
    # ================================================================
    # SERVICE & NON-ECOMMERCE CATEGORIES
    # ================================================================
    
    "Software & Apps": [
        "app", "application", "software", "saas", "platform", "tool", "solution",
        "download", "install", "free", "premium", "subscription", "trial",
        "mobile app", "web app", "desktop", "android app", "ios app", "iphone app",
        "productivity", "business", "utility", "game app", "social app",
        "vpn", "antivirus", "security", "password", "backup", "cloud",
        "crm", "erp", "accounting", "billing", "invoicing", "payroll",
        "project management", "task manager", "calendar", "email", "messenger",
        "photo editing", "video editing", "design", "graphics", "animation",
        "code", "developer", "api", "integration", "automation"
    ],
    
    "Professional Services": [
        "consulting", "consultant", "advisor", "expert", "specialist", "professional",
        "lawyer", "attorney", "legal", "law firm", "advocate", "litigation",
        "accountant", "chartered accountant", "ca", "tax", "audit", "gst",
        "architect", "interior designer", "planner", "construction", "contractor",
        "marketing", "advertising", "branding", "seo", "digital marketing", "social media",
        "web design", "web development", "app development", "software development",
        "freelance", "freelancer", "gig", "remote work", "work from home",
        "recruitment", "hr", "human resources", "staffing", "talent",
        "business consultant", "management consultant", "strategy", "coaching"
    ],
    
    "Events & Conferences": [
        "event", "conference", "summit", "seminar", "webinar", "workshop",
        "expo", "exhibition", "trade show", "fair", "festival", "carnival",
        "meetup", "gathering", "networking", "community", "convention",
        "concert", "show", "performance", "live", "stage", "theater",
        "wedding", "marriage", "ceremony", "reception", "celebration",
        "birthday", "party", "anniversary", "corporate event", "launch",
        "registration", "register", "rsvp", "ticket", "entry", "pass",
        "venue", "hall", "auditorium", "banquet", "conference room",
        "speaker", "keynote", "presentation", "talk", "session", "panel"
    ],
    
    "NGO & Social Causes": [
        "ngo", "non-profit", "nonprofit", "charity", "foundation", "trust",
        "donate", "donation", "fundraise", "fundraising", "crowdfunding", "contribute",
        "cause", "social cause", "awareness", "campaign", "movement", "initiative",
        "help", "support", "volunteer", "volunteering", "community service",
        "education for all", "literacy", "scholarship", "free education",
        "poverty", "hunger", "food bank", "meal", "feed", "nutrition",
        "environment", "climate", "conservation", "green", "eco", "sustainability",
        "women empowerment", "girl child", "gender equality", "rights",
        "health", "medical", "free treatment", "blood donation", "organ donation",
        "animal welfare", "rescue", "shelter", "adopt", "stray", "wildlife",
        "disability", "disabled", "special needs", "inclusive", "accessibility",
        "disaster relief", "emergency", "aid", "humanitarian"
    ],
    
    "Government & Public Services": [
        "government", "govt", "ministry", "department", "public", "citizen",
        "scheme", "yojana", "program", "initiative", "policy", "welfare",
        "aadhaar", "pan card", "passport", "voter id", "ration card", "license",
        "subsidy", "grant", "benefit", "pension", "allowance", "compensation",
        "tax", "income tax", "gst", "customs", "excise", "duty",
        "municipality", "municipal corporation", "panchayat", "ward", "zone",
        "police", "fire brigade", "ambulance", "emergency", "helpline",
        "election", "vote", "voting", "ballot", "candidate", "constituency",
        "public transport", "metro", "bus", "railway", "airport", "port",
        "water supply", "electricity", "sewage", "sanitation", "waste management",
        "vaccination", "immunization", "health card", "hospital", "dispensary"
    ],
    
    "Religion & Spirituality": [
        "temple", "mandir", "church", "mosque", "masjid", "gurdwara", "monastery",
        "god", "goddess", "deity", "divine", "holy", "sacred", "spiritual",
        "prayer", "worship", "puja", "aarti", "bhajan", "kirtan", "namaz",
        "pilgrimage", "yatra", "tirtha", "shrine", "darshan", "blessing",
        "festival", "diwali", "holi", "eid", "christmas", "navratri", "dussehra",
        "pandit", "priest", "imam", "father", "pastor", "guru", "saint",
        "astrology", "horoscope", "kundali", "vastu", "numerology", "palmistry",
        "meditation", "yoga", "mindfulness", "peace", "enlightenment",
        "religious", "faith", "belief", "devotion", "bhakti", "spirituality",
        "ritual", "ceremony", "sanskar", "wedding", "funeral", "ceremony"
    ],
    
    "Dating & Relationships": [
        "dating", "date", "relationship", "love", "romance", "partner", "match",
        "dating app", "matrimony", "marriage", "bride", "groom", "shaadi",
        "single", "singles", "meet", "connect", "chat", "profile",
        "matchmaking", "matchmaker", "arranged", "love marriage", "compatibility",
        "tinder", "bumble", "hinge", "truly madly", "jeevansathi", "shaadi.com",
        "boyfriend", "girlfriend", "soulmate", "life partner", "companion",
        "hookup", "casual", "serious", "commitment", "engagement",
        "online dating", "virtual date", "video call", "messaging"
    ],
    
    "News & Media": [
        "news", "breaking news", "latest", "live", "update", "coverage",
        "newspaper", "media", "press", "journalism", "reporter", "journalist",
        "channel", "tv", "television", "broadcast", "telecast", "live streaming",
        "politics", "election", "government", "policy", "parliament", "assembly",
        "business", "economy", "market", "stock", "finance", "sensex", "nifty",
        "sports", "cricket", "football", "match", "tournament", "score", "highlights",
        "weather", "forecast", "rain", "temperature", "climate", "storm",
        "entertainment", "bollywood", "hollywood", "celebrity", "gossip", "review",
        "investigation", "expose", "report", "exclusive", "interview", "debate",
        "subscribe", "notification", "alert", "bulletin", "headlines"
    ],
    
    "Gaming & Esports": [
        "gaming", "game", "gamer", "play", "player", "gameplay", "stream",
        "esports", "esport", "tournament", "competition", "championship", "league",
        "pubg", "free fire", "call of duty", "fortnite", "valorant", "apex legends",
        "fifa", "pes", "gta", "minecraft", "roblox", "among us", "bgmi",
        "mobile gaming", "pc gaming", "console", "playstation", "xbox", "nintendo",
        "streaming", "twitch", "youtube gaming", "loco", "rooter", "booyah",
        "clan", "guild", "team", "squad", "duo", "solo", "battle royale",
        "fps", "moba", "rpg", "mmorpg", "strategy", "racing", "sports game",
        "controller", "keyboard", "mouse", "headset", "gaming chair", "monitor",
        "win", "victory", "champion", "rank", "level", "xp", "loot", "skin"
    ],
    
    "Crypto & Blockchain": [
        "crypto", "cryptocurrency", "bitcoin", "btc", "ethereum", "eth", "coin",
        "blockchain", "web3", "decentralized", "defi", "dapp", "smart contract",
        "nft", "token", "altcoin", "memecoin", "stablecoin", "usdt", "usdc",
        "trading", "exchange", "wallet", "buy", "sell", "trade", "invest",
        "mining", "staking", "yield", "apy", "liquidity", "pool", "farm",
        "binance", "coinbase", "wazirx", "zebpay", "unocoin", "coinswitch",
        "bull", "bear", "moon", "hodl", "pump", "dump", "dip", "ath",
        "gas fee", "transaction", "transfer", "send", "receive", "address",
        "ledger", "cold wallet", "hot wallet", "security", "private key"
    ]
}

# Business type keywords
BUSINESS_TYPE_KEYWORDS = {
    "E-commerce": ["store", "shop", "mart", "market", "retail", "online store", "e-store", "shopping"],
    "Service Provider": ["services", "solutions", "agency", "consulting", "consultant", "provider", "expert"],
    "Brand": ["official", "brand", "company", "inc", "ltd", "pvt", "corporation", "group"],
    "Restaurant": ["restaurant", "cafe", "bistro", "eatery", "diner", "dhaba", "food court"],
    "Healthcare": ["hospital", "clinic", "medical", "health", "care", "nursing home", "polyclinic"],
    "Educational": ["school", "university", "college", "academy", "institute", "coaching", "tuition"]
}

# Special ad category keywords
SPECIAL_CATEGORY_KEYWORDS = {
    "Political": ["election", "vote", "voting", "political", "candidate", "campaign", "politics", "party", 
                 "minister", "government", "democracy", "ballot", "constituency", "rally"],
    "Housing": ["rent", "apartment", "property", "real estate", "housing", "home for", "flat for rent",
               "house for sale", "lease", "tenant", "landlord", "mortgage"],
    "Employment": ["job", "hiring", "career", "employment", "work", "position", "vacancy", "recruit",
                  "opening", "join", "apply", "resume", "cv", "interview"],
    "Credit": ["loan", "credit", "finance", "mortgage", "lending", "interest rate", "borrow",
              "credit card", "personal loan", "emi", "refinance", "debt"]
}

# Industry mapping
INDUSTRY_MAPPING = {
    "Electronics": "Technology",
    "Fashion": "Retail & Fashion",
    "Food & Beverage": "Hospitality",
    "Health & Beauty": "Healthcare & Beauty",
    "Automotive": "Automotive",
    "Real Estate": "Real Estate",
    "Education": "Education",
    "Travel": "Travel & Tourism",
    "Entertainment": "Entertainment & Media",
    "Sports": "Sports & Fitness",
    "Home & Garden": "Home & Living",
    "Baby & Kids": "Family & Children",
    "Pet Supplies": "Pets & Animals",
    "Finance & Insurance": "Financial Services",
    "Jewelry & Watches": "Luxury & Accessories",
    "Books & Media": "Publishing & Media",
    
    # Service-based / Non-ecommerce
    "Software & Apps": "Technology & Software",
    "Professional Services": "Business Services",
    "Events & Conferences": "Events & Hospitality",
    "NGO & Social Causes": "Non-Profit & Social Impact",
    "Government & Public Services": "Government & Public Sector",
    "Religion & Spirituality": "Religion & Culture",
    "Dating & Relationships": "Social & Relationships",
    "News & Media": "Media & Journalism",
    "Gaming & Esports": "Gaming & Entertainment",
    "Crypto & Blockchain": "Financial Technology"
}


