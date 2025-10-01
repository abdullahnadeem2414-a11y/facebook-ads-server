"""
Brand Directory - Maps known brand names to their correct categories
This ensures brands are correctly classified even if ad text is ambiguous
"""

# Format: "Brand Name": "Category"
KNOWN_BRANDS = {
    # === PAKISTANI/SOUTH ASIAN FASHION BRANDS ===
    "khaadi": "Fashion",
    "khaadii": "Fashion",
    "khadi": "Fashion",
    "gul ahmed": "Fashion",
    "gul ahmad": "Fashion",
    "gulahmed": "Fashion",
    "sapphire": "Fashion",
    "junaid jamshed": "Fashion",
    "j.": "Fashion",
    "j dot": "Fashion",
    "alkaram": "Fashion",
    "al karam": "Fashion",
    "nishat": "Fashion",
    "nishat linen": "Fashion",
    "outfitters": "Fashion",
    "generation": "Fashion",
    "ethnic": "Fashion",
    "sana safinaz": "Fashion",
    "maria b": "Fashion",
    "elan": "Fashion",
    "zainab chottani": "Fashion",
    "asim jofa": "Fashion",
    "bonanza satrangi": "Fashion",
    "limelight": "Fashion",
    "cross stitch": "Fashion",
    "bareeze": "Fashion",
    "charcoal": "Fashion",
    "chen one": "Fashion",
    "ideas": "Fashion",
    "break out": "Fashion",
    "engine": "Fashion",
    "cambridge": "Fashion",
    "stoneage": "Fashion",
    "hang ten": "Fashion",
    
    # === INTERNATIONAL FASHION BRANDS ===
    "zara": "Fashion",
    "h&m": "Fashion",
    "hm": "Fashion",
    "uniqlo": "Fashion",
    "forever 21": "Fashion",
    "mango": "Fashion",
    "gap": "Fashion",
    "levi's": "Fashion",
    "levis": "Fashion",
    "nike": "Fashion",
    "adidas": "Fashion",
    "puma": "Fashion",
    "reebok": "Fashion",
    "gucci": "Fashion",
    "prada": "Fashion",
    "louis vuitton": "Fashion",
    "lv": "Fashion",
    "chanel": "Fashion",
    "dior": "Fashion",
    "versace": "Fashion",
    "armani": "Fashion",
    "burberry": "Fashion",
    "calvin klein": "Fashion",
    "tommy hilfiger": "Fashion",
    "ralph lauren": "Fashion",
    
    # === ELECTRONICS BRANDS ===
    "samsung": "Electronics",
    "apple": "Electronics",
    "xiaomi": "Electronics",
    "mi": "Electronics",
    "oppo": "Electronics",
    "vivo": "Electronics",
    "realme": "Electronics",
    "oneplus": "Electronics",
    "huawei": "Electronics",
    "honor": "Electronics",
    "nokia": "Electronics",
    "motorola": "Electronics",
    "sony": "Electronics",
    "lg": "Electronics",
    "dell": "Electronics",
    "hp": "Electronics",
    "lenovo": "Electronics",
    "asus": "Electronics",
    "acer": "Electronics",
    "haier": "Electronics",
    "dawlance": "Electronics",
    "pel": "Electronics",
    "orient": "Electronics",
    
    # === FOOD & BEVERAGE BRANDS ===
    "mcdonald's": "Food & Beverage",
    "mcdonalds": "Food & Beverage",
    "kfc": "Food & Beverage",
    "burger king": "Food & Beverage",
    "subway": "Food & Beverage",
    "pizza hut": "Food & Beverage",
    "domino's": "Food & Beverage",
    "dominos": "Food & Beverage",
    "starbucks": "Food & Beverage",
    "dunkin": "Food & Beverage",
    "coca cola": "Food & Beverage",
    "pepsi": "Food & Beverage",
    "nestle": "Food & Beverage",
    "lays": "Food & Beverage",
    "cheetos": "Food & Beverage",
    "shan": "Food & Beverage",
    "national foods": "Food & Beverage",
    "kolson": "Food & Beverage",
    "tapal": "Food & Beverage",
    "lipton": "Food & Beverage",
    
    # === AUTOMOTIVE BRANDS ===
    "toyota": "Automotive",
    "honda": "Automotive",
    "suzuki": "Automotive",
    "hyundai": "Automotive",
    "kia": "Automotive",
    "bmw": "Automotive",
    "mercedes": "Automotive",
    "audi": "Automotive",
    "nissan": "Automotive",
    "mazda": "Automotive",
    "mitsubishi": "Automotive",
    "changan": "Automotive",
    "mg": "Automotive",
    "proton": "Automotive",
    "united": "Automotive",
    "prince": "Automotive",
    
    # === BEAUTY & COSMETICS ===
    "l'oreal": "Health & Beauty",
    "loreal": "Health & Beauty",
    "maybelline": "Health & Beauty",
    "revlon": "Health & Beauty",
    "mac": "Health & Beauty",
    "nyx": "Health & Beauty",
    "lakme": "Health & Beauty",
    "garnier": "Health & Beauty",
    "olay": "Health & Beauty",
    "dove": "Health & Beauty",
    "nivea": "Health & Beauty",
    "ponds": "Health & Beauty",
    "fair & lovely": "Health & Beauty",
    "khaadi beauty": "Health & Beauty",
    "j. beauty": "Health & Beauty",
    
    # === E-COMMERCE PLATFORMS ===
    "daraz": "Software & Apps",
    "amazon": "Software & Apps",
    "alibaba": "Software & Apps",
    "flipkart": "Software & Apps",
    "ebay": "Software & Apps",
    "shopify": "Software & Apps",
    
    # === REAL ESTATE (ACTUAL) ===
    "dha": "Real Estate",
    "bahria town": "Real Estate",
    "emaar": "Real Estate",
    "zameen": "Real Estate",
    "graana": "Real Estate",
    "lamudi": "Real Estate",
    
    # === EDUCATION ===
    "beaconhouse": "Education",
    "city school": "Education",
    "roots": "Education",
    "lgs": "Education",
    "lums": "Education",
    "nust": "Education",
    "iba": "Education",
    
    # === BANKS & FINANCE ===
    "hbl": "Finance & Insurance",
    "ubl": "Finance & Insurance",
    "mcb": "Finance & Insurance",
    "allied bank": "Finance & Insurance",
    "bank alfalah": "Finance & Insurance",
    "meezan bank": "Finance & Insurance",
    "easypaisa": "Finance & Insurance",
    "jazzcash": "Finance & Insurance",
    
    # === TELECOM ===
    "jazz": "Software & Apps",  # Jazz Pakistan (Telecom + JazzCash)
    "telenor": "Software & Apps",
    "zong": "Software & Apps",
    "ufone": "Software & Apps",
}


def get_category_from_brand(brand_name: str) -> str:
    """
    Get category from brand name (case-insensitive lookup)
    Returns None if brand not found
    """
    if not brand_name:
        return None
    
    brand_lower = brand_name.lower().strip()
    
    # Direct lookup
    if brand_lower in KNOWN_BRANDS:
        return KNOWN_BRANDS[brand_lower]
    
    # Partial match (e.g., "Khaadi Official" → "khaadi")
    for known_brand, category in KNOWN_BRANDS.items():
        if known_brand in brand_lower or brand_lower in known_brand:
            return category
    
    return None

