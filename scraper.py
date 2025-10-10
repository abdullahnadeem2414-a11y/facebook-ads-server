import asyncio
from playwright.async_api import async_playwright
from category_keywords import CATEGORY_KEYWORDS, BUSINESS_TYPE_KEYWORDS, SPECIAL_CATEGORY_KEYWORDS, INDUSTRY_MAPPING
from brand_directory import get_category_from_brand

async def scrape_fb_ad_video(url: str) -> dict:
    """
    Opens a Facebook Ad Library page, extracts the video URL and ad metadata.
    Returns dict with video_url and metadata (advertiser, start_date, platforms, etc.)
    """
    async with async_playwright() as p:
        # Enhanced browser options for better reliability
        browser = await p.chromium.launch(
            headless=True,
            args=[
                '--no-sandbox',
                '--disable-setuid-sandbox',
                '--disable-dev-shm-usage',
                '--disable-accelerated-2d-canvas',
                '--no-first-run',
                '--no-zygote',
                '--single-process',
                '--disable-gpu'
            ]
        )
        
        # Create context with better settings
        context = await browser.new_context(
            viewport={'width': 1920, 'height': 1080},
            user_agent='Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'
        )
        page = await context.new_page()
        
        # Store video URLs found in network requests
        video_urls = []
        
        # Store comprehensive ad metadata (matching Facebook Ad Library API fields)
        ad_metadata = {
            # Page Information
            "page_id": None,
            "page_name": None,
            
            # Categories & Classification
            "ad_category": None,  # Main category (e.g., Electronics, Fashion)
            "ad_subcategory": None,  # Subcategory (e.g., Mobile Phones, Shoes)
            "page_category": None,  # Facebook page category
            "business_type": None,  # Type of business
            "industry": None,  # Industry sector
            "product_category": None,  # Product category if applicable
            "special_ad_category": None,  # Housing, Employment, Credit, Political
            
            # Ad Creative Fields (advertiser-provided text)
            "ad_creative_bodies": [],  # Main ad text/primary message
            "ad_creative_link_titles": [],  # Headlines (bold text)
            "ad_creative_link_captions": [],  # Small caption under link/video
            "ad_creative_link_descriptions": [],  # Extra description text
            
            # Ad Identification
            "ad_id": None,
            "ad_creation_time": None,
            "ad_start_date": None,
            "ad_snapshot_url": None,
            
            # Audience & Transparency
            "ad_reached_countries": [],
            "ad_active_status": None,  # ACTIVE or INACTIVE
            "platforms": [],  # Facebook, Instagram, Messenger, Audience Network
            "languages": [],
            
            # Spend & Performance (political/issue ads only)
            "impressions": None,
            "spend": None,
            "currency": None,
            "funding_entity": None,  # Who paid for the ad
            
            # Additional fields
            "demographic_distribution": None,
            "delivery_start_time": None,
            "publisher_platforms": [],
            "estimated_audience_size": None
        }

        try:
            # Monitor network requests for video files
            async def handle_response(response):
                url = response.url
                if any(ext in url.lower() for ext in ['.mp4', '.webm', '.ogg', '.avi', '.mov']):
                    print(f"Found video URL in network request: {url}")
                    video_urls.append(url)
            
            page.on("response", handle_response)
            
            # Go to Ad Library URL with retry logic
            print(f"Navigating to: {url}")
            max_retries = 3
            for attempt in range(max_retries):
                try:
                    if attempt > 0:
                        print(f"Retry attempt {attempt + 1}/{max_retries}")
                        await page.wait_for_timeout(2000 * (attempt + 1))  # Progressive delay
                    
                    await page.goto(url, wait_until="networkidle", timeout=60000)
                    print("✅ Successfully loaded page")
                    break
                except Exception as e:
                    print(f"⚠️ Attempt {attempt + 1} failed: {str(e)}")
                    if attempt == max_retries - 1:
                        print("❌ All retry attempts failed")
                        await browser.close()
                        return {
                            "video_url": None,
                            "metadata": {
                                "error": f"Failed to load page after {max_retries} attempts: {str(e)}",
                                "url": url
                            }
                        }
            else:
                print("🔄 Trying alternative loading strategy...")
                try:
                    await page.goto(url, wait_until="domcontentloaded", timeout=30000)
                    await page.wait_for_timeout(5000)  # Extra wait for dynamic content
                    print("✅ Successfully loaded with alternative strategy")
                except Exception as e:
                    print(f"❌ Alternative loading also failed: {str(e)}")
                    await browser.close()
                    return {
                        "video_url": None,
                        "metadata": {
                            "error": f"Failed to load page after multiple attempts: {str(e)}",
                            "url": url
                        }
                    }
            
            # Wait for dynamic content to load
            await page.wait_for_timeout(3000)
            
            # Try to close login popup if it appears
            try:
                close_selectors = [
                    "[aria-label='Close']",
                    "[data-testid='close-button']",
                    ".close-button",
                    "[role='button'][aria-label*='close']",
                    "[role='button'][aria-label*='Close']",
                    "button[aria-label*='close']",
                    "button[aria-label*='Close']",
                    "[data-testid='modal-close-button']",
                    ".modal-close",
                    "[aria-label='Close dialog']"
                ]
                
                for selector in close_selectors:
                    close_btn = await page.query_selector(selector)
                    if close_btn:
                        print(f"Found close button with selector: {selector}")
                        await close_btn.click()
                        print("Clicked close button")
                        await page.wait_for_timeout(2000)
                        break
                        
            except Exception as e:
                print(f"Error closing popup: {e}")
            
            # Wait for video to load and network requests to complete
            print("Waiting for video to load...")
            await page.wait_for_timeout(5000)
            
            # === TRY TO EXPAND AD DETAILS ===
            print("\n🔍 Looking for 'See details' or expand buttons...")
            expand_buttons = [
                "text=/See details/i",
                "text=/See more/i",
                "text=/مزید دیکھیں/",  # Urdu "See more"
                "text=/تفصیلات/",  # Urdu "Details"
                "[aria-label*='See']",
                "[aria-label*='details']",
                "[aria-label*='more']",
                "button:has-text('See')",
                "div[role='button']:has-text('See')",
                "div[role='button']:has-text('more')",
                "[data-testid='see-more-button']",
                "[data-testid='expand-button']"
            ]
            
            for selector in expand_buttons:
                try:
                    button = await page.query_selector(selector)
                    if button:
                        await button.click()
                        print(f"✓ Clicked expand button: {selector}")
                        await page.wait_for_timeout(2000)
                        break
                except:
                    continue
            
            # Scroll down to load all content
            print("📜 Scrolling to load all content...")
            for _ in range(3):
                await page.evaluate("window.scrollBy(0, 500)")
                await page.wait_for_timeout(1000)
            
            # Extract comprehensive ad metadata from page
            try:
                print("Extracting detailed ad metadata...")
                
                # Get full page content for pattern matching
                page_content = await page.content()
                page_text = await page.inner_text('body')
                
                # ============================================================
                # 1. PAGE INFORMATION
                # ============================================================
                
                # Extract page_id from URL or links
                import re
                page_id_match = re.search(r'page_id[=:](\d+)', page_content)
                if page_id_match:
                    ad_metadata["page_id"] = page_id_match.group(1)
                    print(f"✓ Page ID: {ad_metadata['page_id']}")
                
                # Extract page_name (advertiser name)
                page_name_selectors = [
                    "[data-testid='page-name']",
                    "a[href*='view_all_page_id=']",
                    "div[role='heading'] a",
                    "h2 a", "h3 a",
                    ".x1lliihq.x6ikm8r.x10wlt62",
                    "span[dir='auto'] a[href*='facebook.com']"
                ]
                
                for selector in page_name_selectors:
                    try:
                        elements = await page.query_selector_all(selector)
                        for element in elements:
                            text = await element.inner_text()
                            if text and 2 < len(text) < 200 and not text.startswith('http'):
                                ad_metadata["page_name"] = text.strip()
                                print(f"✓ Page Name: {ad_metadata['page_name']}")
                                break
                        if ad_metadata["page_name"]:
                            break
                    except:
                        continue
                
                # ============================================================
                # 2. AD CREATIVE FIELDS (Most Important!)
                # ============================================================
                
                # Track all found text to avoid duplicates
                seen_texts = set()
                
                # Extract ad_creative_bodies (main ad text) - ENHANCED
                # PRIORITY: Look for ad-specific containers FIRST before generic selectors
                body_selectors = [
                    # Facebook-specific data attributes (HIGHEST PRIORITY)
                    "div[data-testid='ad-creative-body']",
                    "div[data-ad-comet-preview='message']",
                    "[data-ad-preview='message']",
                    "div[data-ad-preview='body']",
                    "[data-testid='post_message']",
                    
                    # Ad details section
                    "div[data-testid='ad-details'] div[dir='auto']",
                    "div[class*='ad-details'] div[dir='auto']",
                    
                    # Generic text containers in ads
                    "div[dir='auto'][role='article'] div[dir='auto']:not([role='button'])",
                    "div[data-ad-preview] div[dir='auto']",
                    "article div[dir='auto']:not([role='button'])",
                    
                    # Common Facebook class patterns
                    "div.x1iorvi4.xjkvuk6.x4uap5",  # Post text container
                    "div.xdj266r.x11i5rnm.xat24cr",  # Text content
                    ".x193iq5w.xeuugli",  # Text styling
                ]
                
                print("Extracting ad creative bodies...")
                for selector in body_selectors:
                    try:
                        elements = await page.query_selector_all(selector)
                        for element in elements:
                            try:
                                text = await element.inner_text()
                                if text and 15 < len(text) < 10000:  # Minimum 15 chars for meaningful text
                                    clean_text = text.strip()
                                    
                                    # Skip if too short or already seen
                                    if len(clean_text) < 15 or clean_text in seen_texts:
                                        continue
                                    
                                    # Skip common UI elements and error messages (English + Urdu/Arabic)
                                    skip_patterns = [
                                        # English UI elements
                                        'log in', 'sign up', 'forgot password', 'create account',
                                        'email or phone', 'password', 'learn more button',
                                        'see more', 'view original', 'sponsored', 'facebook',
                                        'sorry, we\'re having trouble', 'trouble playing',
                                        'property ads',  # Common UI noise
                                        
                                        # Urdu/Arabic UI elements (EXPANDED!)
                                        'لاگ ان', 'اکاؤنٹ بھول', 'پاس ورڈ', 'ای میل',
                                        'معذرت', 'مشکل پیش', 'مزيد جانیں', 'مزید دیکھیں',
                                        'نیا اکاؤنٹ', 'اصل آڈیو',
                                        'یہاں ورڈ یہاں گیا',  # Common UI glitch text
                                        'لنک ان کریں',  # "Log in" in Urdu
                                        'سائن',  # "Sign"
                                        'پر مزید دیکھیں',  # "See more on"
                                        'فون نمبر',  # "Phone number"
                                        'پاس ورڈ',  # "Password"
                                        'یہ اکاؤنٹ بنائیں',  # "Create account"
                                        
                                        # Generic noise
                                        'public', 'پبلک'
                                    ]
                                    
                                    # BETTER FILTERING: Skip if contains 2+ UI patterns (likely noise)
                                    skip_count = sum(1 for pattern in skip_patterns if pattern in clean_text.lower())
                                    if skip_count >= 2:
                                        continue
                                    
                                    if any(skip in clean_text.lower() for skip in skip_patterns):
                                        continue
                                    
                                    # Add to bodies
                                    ad_metadata["ad_creative_bodies"].append(clean_text)
                                    seen_texts.add(clean_text)
                                    print(f"   Found body text: {clean_text[:100]}...")
                            except:
                                continue
                    except:
                        continue
                
                # Remove duplicates and sort by length (longer = more complete)
                ad_metadata["ad_creative_bodies"] = sorted(
                    list(dict.fromkeys(ad_metadata["ad_creative_bodies"])),
                    key=len,
                    reverse=True
                )
                
                if ad_metadata["ad_creative_bodies"]:
                    print(f"✓ Ad Creative Bodies ({len(ad_metadata['ad_creative_bodies'])} unique texts found)")
                    for i, body in enumerate(ad_metadata["ad_creative_bodies"][:3], 1):
                        print(f"   #{i}: {body[:120]}...")
                
                # Extract ad_creative_link_titles (headlines - bold text) - ENHANCED
                title_selectors = [
                    "div[data-testid='ad-creative-link-title']",
                    "[data-ad-preview='headline']",
                    "a[role='link'] > span[class*='x1lliihq']",
                    "h2", "h3", "h4",  # Heading tags
                    "strong", "b",  # Bold text
                    "span[class*='x1jx94hy']",  # Bold styling
                    "div[class*='x1e56ztr']"
                ]
                
                print("Extracting ad titles/headlines...")
                for selector in title_selectors:
                    try:
                        elements = await page.query_selector_all(selector)
                        for element in elements:
                            try:
                                text = await element.inner_text()
                                if text and 5 < len(text) < 500:
                                    clean_text = text.strip()
                                    
                                    # Skip if already in bodies or seen
                                    if clean_text in seen_texts:
                                        continue
                                    
                                    # Skip UI elements
                                    if any(skip in clean_text.lower() for skip in ['log in', 'sign up', 'password', 'email']):
                                        continue
                                    
                                    ad_metadata["ad_creative_link_titles"].append(clean_text)
                                    seen_texts.add(clean_text)
                                    print(f"   Found title: {clean_text[:80]}...")
                            except:
                                continue
                    except:
                        continue
                
                # Remove duplicates
                ad_metadata["ad_creative_link_titles"] = list(dict.fromkeys(ad_metadata["ad_creative_link_titles"]))
                
                if ad_metadata["ad_creative_link_titles"]:
                    print(f"✓ Link Titles ({len(ad_metadata['ad_creative_link_titles'])} found)")
                
                # Extract ad_creative_link_captions (small text under video/link)
                caption_selectors = [
                    "div[data-testid='ad-creative-link-caption']",
                    "span[class*='x1lliihq'][class*='x6ikm8r'][class*='x10wlt62']",
                    "div[class*='x1xmf6yo'] > span"
                ]
                
                for selector in caption_selectors:
                    try:
                        elements = await page.query_selector_all(selector)
                        for element in elements:
                            text = await element.inner_text()
                            if text and 2 < len(text) < 300:
                                clean_text = text.strip()
                                if clean_text not in ad_metadata["ad_creative_link_captions"] and \
                                   clean_text not in ad_metadata["ad_creative_bodies"] and \
                                   clean_text not in ad_metadata["ad_creative_link_titles"]:
                                    ad_metadata["ad_creative_link_captions"].append(clean_text)
                    except:
                        continue
                
                if ad_metadata["ad_creative_link_captions"]:
                    print(f"✓ Link Captions ({len(ad_metadata['ad_creative_link_captions'])}): {ad_metadata['ad_creative_link_captions'][0][:60]}...")
                
                # Extract ad_creative_link_descriptions
                desc_selectors = [
                    "div[data-testid='ad-creative-link-description']",
                    "div[data-ad-preview='description']"
                ]
                
                for selector in desc_selectors:
                    try:
                        elements = await page.query_selector_all(selector)
                        for element in elements:
                            text = await element.inner_text()
                            if text and 10 < len(text) < 2000:
                                clean_text = text.strip()
                                if clean_text not in ad_metadata["ad_creative_link_descriptions"]:
                                    ad_metadata["ad_creative_link_descriptions"].append(clean_text)
                    except:
                        continue
                
                if ad_metadata["ad_creative_link_descriptions"]:
                    print(f"✓ Link Descriptions ({len(ad_metadata['ad_creative_link_descriptions'])})")
                
                # ============================================================
                # 3. AD IDENTIFICATION
                # ============================================================
                
                # Extract ad_id from URL
                ad_id_match = re.search(r'ad_id[=:](\d+)', url)
                if not ad_id_match:
                    ad_id_match = re.search(r'/(\d{15,})', url)  # Long numeric ID
                if ad_id_match:
                    ad_metadata["ad_id"] = ad_id_match.group(1)
                    print(f"✓ Ad ID: {ad_metadata['ad_id']}")
                
                # Set ad_snapshot_url (the current URL)
                ad_metadata["ad_snapshot_url"] = url
                print(f"✓ Ad Snapshot URL: {url[:80]}...")
                
                # Extract ad_start_date / ad_creation_time
                date_patterns = [
                    r'Started running on ([A-Za-z]+ \d+, \d{4})',
                    r'Started ([A-Za-z]+ \d+, \d{4})',
                    r'Created: ([A-Za-z]+ \d+, \d{4})'
                ]
                
                for pattern in date_patterns:
                    date_match = re.search(pattern, page_text)
                    if date_match:
                        ad_metadata["ad_start_date"] = date_match.group(1)
                        ad_metadata["ad_creation_time"] = date_match.group(1)
                        print(f"✓ Start Date: {ad_metadata['ad_start_date']}")
                        break
                
                if not ad_metadata["ad_start_date"]:
                    # Try with selectors
                    date_element = await page.query_selector("text=/Started running/i")
                    if date_element:
                        date_text = await date_element.inner_text()
                        ad_metadata["ad_start_date"] = date_text.strip()
                        print(f"✓ Start Date: {ad_metadata['ad_start_date']}")
                
                # ============================================================
                # 4. AUDIENCE & TRANSPARENCY
                # ============================================================
                
                # Extract ad_active_status
                if "Active" in page_text:
                    ad_metadata["ad_active_status"] = "ACTIVE"
                elif "Inactive" in page_text or "stopped running" in page_text.lower():
                    ad_metadata["ad_active_status"] = "INACTIVE"
                
                if ad_metadata["ad_active_status"]:
                    print(f"✓ Status: {ad_metadata['ad_active_status']}")
                
                # Extract platforms
                if "Instagram" in page_text:
                    ad_metadata["platforms"].append("Instagram")
                if "Facebook" in page_text or "facebook" in url.lower():
                    ad_metadata["platforms"].append("Facebook")
                if "Messenger" in page_text:
                    ad_metadata["platforms"].append("Messenger")
                if "Audience Network" in page_text:
                    ad_metadata["platforms"].append("Audience Network")
                
                if ad_metadata["platforms"]:
                    print(f"✓ Platforms: {', '.join(ad_metadata['platforms'])}")
                
                # Extract ad_reached_countries
                countries_match = re.findall(r'Countries?: ([A-Za-z, ]+)', page_text)
                if countries_match:
                    countries_text = countries_match[0]
                    ad_metadata["ad_reached_countries"] = [c.strip() for c in countries_text.split(',')]
                    print(f"✓ Countries: {', '.join(ad_metadata['ad_reached_countries'][:3])}...")
                
                # Extract languages
                lang_match = re.search(r'Languages?: ([A-Za-z, ]+)', page_text)
                if lang_match:
                    lang_text = lang_match.group(1)
                    ad_metadata["languages"] = [l.strip() for l in lang_text.split(',')]
                    print(f"✓ Languages: {', '.join(ad_metadata['languages'])}")
                
                # ============================================================
                # 5. SPEND & PERFORMANCE (Political/Issue Ads)
                # ============================================================
                
                # Extract impressions
                impressions_match = re.search(r'([\d,]+(?:-[\d,]+)?)\s+impressions', page_text, re.IGNORECASE)
                if impressions_match:
                    ad_metadata["impressions"] = impressions_match.group(1)
                    print(f"✓ Impressions: {ad_metadata['impressions']}")
                
                # Extract spend and currency
                spend_match = re.search(r'([A-Z$€£¥]+)\s*([\d,]+(?:-[\d,]+)?)', page_text)
                if spend_match:
                    ad_metadata["currency"] = spend_match.group(1)
                    ad_metadata["spend"] = spend_match.group(2)
                    print(f"✓ Spend: {ad_metadata['currency']} {ad_metadata['spend']}")
                
                # Extract funding_entity (who paid for the ad)
                funding_match = re.search(r'Paid for by ([^\.\\n]+)', page_text)
                if funding_match:
                    ad_metadata["funding_entity"] = funding_match.group(1).strip()
                    print(f"✓ Funded By: {ad_metadata['funding_entity']}")
                
                # ============================================================
                # 6. ADDITIONAL FIELDS
                # ============================================================
                
                # Extract demographic distribution
                demo_element = await page.query_selector("text=/Age and gender/i")
                if demo_element:
                    try:
                        parent = demo_element
                        for _ in range(3):  # Go up 3 levels
                            parent = await parent.evaluate("el => el.parentElement")
                        demo_text = await parent.inner_text()
                        ad_metadata["demographic_distribution"] = demo_text.strip()
                        print(f"✓ Demographics captured")
                    except:
                        pass
                
                # Extract estimated audience size
                audience_match = re.search(r'([\d,]+(?:-[\d,]+)?)\s+people', page_text)
                if audience_match:
                    ad_metadata["estimated_audience_size"] = audience_match.group(1)
                    print(f"✓ Estimated Audience: {ad_metadata['estimated_audience_size']} people")
                
                # ============================================================
                # 7. CATEGORY & CLASSIFICATION EXTRACTION - IMPROVED
                # ============================================================
                print("\n🏷️ Extracting categories and classification...")
                
                # === TIER 1: BRAND RECOGNITION (HIGHEST PRIORITY) ===
                if ad_metadata["page_name"]:
                    brand_category = get_category_from_brand(ad_metadata["page_name"])
                    if brand_category:
                        ad_metadata["ad_category"] = brand_category
                        print(f"✅ Category from brand: {brand_category} (Brand: {ad_metadata['page_name']})")
                
                # === TIER 2: EXPLICIT CATEGORY FROM DOM/TEXT ===
                if not ad_metadata["ad_category"]:
                    # STRATEGY 1: Look for category in visible text patterns
                    category_patterns = [
                        r'Category:\s*([^\n<]+)',
                        r'Category\s*[•·]\s*([^\n<]+)',
                        r'Page\s*[•·]\s*([^\n<]+)',
                        r'Business\s*[•·]\s*([^\n<]+)',
                        r'Industry:\s*([^\n<]+)',
                        r'Ad\s*Category:\s*([^\n<]+)',
                        r'"pageCategory":\s*"([^"]+)"',
                        r'data-page-category="([^"]+)"'
                    ]
                    
                    for pattern in category_patterns:
                        matches = re.findall(pattern, page_text, re.IGNORECASE)
                        for match in matches:
                            category = match.strip()
                            if 2 < len(category) < 50 and category not in ['', 'Sponsored', 'Facebook', 'Instagram']:
                                if not ad_metadata["page_category"]:
                                    ad_metadata["page_category"] = category
                                    print(f"✓ Page Category: {category}")
                                if not ad_metadata["ad_category"]:
                                    ad_metadata["ad_category"] = category
                                    print(f"✓ Ad Category (text): {category}")
                                    break
                        
                        if ad_metadata["ad_category"]:
                            break
                
                # === TIER 3: JSON-LD STRUCTURED DATA ===
                if not ad_metadata["ad_category"]:
                    try:
                        script_selectors = [
                            "script[type='application/ld+json']",
                            "script[type='application/json']"
                        ]
                        
                        for selector in script_selectors:
                            scripts = await page.query_selector_all(selector)
                            for script in scripts:
                                try:
                                    content = await script.inner_text()
                                    if content:
                                        category_matches = re.findall(r'"category":\s*"([^"]+)"', content, re.IGNORECASE)
                                        for match in category_matches:
                                            if len(match) < 50:
                                                ad_metadata["ad_category"] = match
                                                print(f"✓ Ad Category (JSON-LD): {match}")
                                                break
                                        if ad_metadata["ad_category"]:
                                            break
                                except:
                                    continue
                            if ad_metadata["ad_category"]:
                                break
                    except:
                        pass
                
                # === TIER 4: ENHANCED KEYWORD-BASED INFERENCE ===
                if not ad_metadata["ad_category"]:
                    print("   Using enhanced keyword analysis...")
                    
                    # Combine all available text
                    all_text = " ".join(
                        ad_metadata["ad_creative_bodies"] + 
                        ad_metadata["ad_creative_link_titles"] + 
                        ad_metadata["ad_creative_link_descriptions"] +
                        ([ad_metadata["page_name"]] if ad_metadata["page_name"] else [])
                    ).lower()
                    
                    # Enhanced scoring with word boundaries
                    category_scores = {}
                    
                    for category, keywords in CATEGORY_KEYWORDS.items():
                        score = 0
                        keyword_matches = []
                        
                        for keyword in keywords:
                            # Exact word matching (better than substring)
                            if re.search(r'\b' + re.escape(keyword.lower()) + r'\b', all_text):
                                score += 3  # Higher weight for exact matches
                                keyword_matches.append(keyword)
                            elif keyword.lower() in all_text:
                                score += 1  # Lower weight for partial matches
                        
                        # Bonus for multiple matches
                        if len(keyword_matches) >= 2:
                            score += 2
                        
                        if score > 0:
                            category_scores[category] = {
                                'score': score,
                                'matches': keyword_matches
                            }
                    
                    # Assign category with highest score (minimum threshold)
                    if category_scores:
                        best_category = max(category_scores, key=lambda x: category_scores[x]['score'])
                        best_score = category_scores[best_category]['score']
                        
                        # Only assign if confident enough
                        if best_score >= 2:  # Minimum 2 points threshold
                            ad_metadata["ad_category"] = best_category
                            print(f"✓ Ad Category (AI): {best_category} (score: {best_score}, matches: {', '.join(category_scores[best_category]['matches'][:3])})")
                        else:
                            ad_metadata["ad_category"] = "Uncategorized"
                            print(f"⚠️ Low confidence - marked as Uncategorized")
                    else:
                        ad_metadata["ad_category"] = "Uncategorized"
                
                # === SUBCATEGORY ===
                if ad_metadata["ad_category"] and not ad_metadata["ad_subcategory"]:
                    ad_metadata["ad_subcategory"] = ad_metadata["ad_category"]
                
                # === BUSINESS TYPE DETECTION ===
                if ad_metadata["page_name"]:
                    page_name_lower = ad_metadata["page_name"].lower()
                    business_scores = {}
                    
                    for business_type, keywords in BUSINESS_TYPE_KEYWORDS.items():
                        score = sum(1 for keyword in keywords if keyword in page_name_lower)
                        if score > 0:
                            business_scores[business_type] = score
                    
                    if business_scores:
                        best_business = max(business_scores, key=business_scores.get)
                        ad_metadata["business_type"] = best_business
                        print(f"✓ Business Type: {best_business}")
                
                # === SPECIAL AD CATEGORY (Political, Housing, etc.) ===
                page_text_lower = page_text.lower()
                for category, keywords in SPECIAL_CATEGORY_KEYWORDS.items():
                    matches = sum(1 for keyword in keywords if keyword in page_text_lower)
                    if matches >= 2:  # Require at least 2 keyword matches
                        ad_metadata["special_ad_category"] = category
                        print(f"✓ Special Ad Category: {category} ({matches} indicators)")
                        break
                
                # === INDUSTRY MAPPING ===
                if ad_metadata["ad_category"]:
                    ad_metadata["industry"] = INDUSTRY_MAPPING.get(ad_metadata["ad_category"], "Other")
                    print(f"✓ Industry: {ad_metadata['industry']}")
                
                print(f"✅ Metadata extraction complete!")
                        
            except Exception as e:
                print(f"❌ Error extracting ad metadata: {e}")
                import traceback
                traceback.print_exc()
            
            # Try to click play button to trigger video loading
            try:
                play_selectors = [
                    "[aria-label*='Play']",
                    "[data-testid*='play']",
                    ".play-button",
                    "button[aria-label*='play']",
                    "[role='button'][aria-label*='play']"
                ]
                
                for selector in play_selectors:
                    play_btn = await page.query_selector(selector)
                    if play_btn:
                        print(f"Found play button with selector: {selector}")
                        await play_btn.click()
                        print("Clicked play button")
                        await page.wait_for_timeout(3000)
                        break
            except Exception as e:
                print(f"Error clicking play button: {e}")
            
            # Take a screenshot for debugging
            await page.screenshot(path="debug_page.png")
            print("Screenshot saved as debug_page.png")
            
            print(f"Page title: {await page.title()}")
            print(f"Page URL: {page.url}")
            
            # Check if we found any video URLs in network requests
            if video_urls:
                print(f"Found {len(video_urls)} video URLs in network requests")
                
                # Filter out segment URLs (those with bytestart/byteend parameters)
                full_video_urls = []
                for url in video_urls:
                    if 'bytestart=' not in url and 'byteend=' not in url:
                        full_video_urls.append(url)
                
                if full_video_urls:
                    print(f"Found {len(full_video_urls)} full video URLs")
                    await browser.close()
                    return {
                        "video_url": full_video_urls[0],
                        "metadata": ad_metadata
                    }
                else:
                    # If no full URLs, try to construct one from segments
                    if video_urls:
                        # Remove bytestart/byteend parameters from the first URL
                        base_url = video_urls[0].split('&bytestart=')[0]
                        print(f"Using base URL without segments: {base_url}")
                        await browser.close()
                        return {
                            "video_url": base_url,
                            "metadata": ad_metadata
                        }
            
            # Fallback: Try to find video elements in DOM
            print("No video URLs found in network requests, trying DOM selectors...")
            
            video_selectors = [
                "video",
                "video[src]",
                "video source",
                "[data-testid*='video']",
                ".video-container video",
                "iframe[src*='video']",
                "[role='video']",
                ".video-player video",
                "div[data-video]",
                "canvas[data-video]",
                "[data-testid='video_player'] video",
                "[data-testid='video_player']",
                ".x1i10hfl video",
                "[aria-label*='video']",
                "[aria-label*='Video']"
            ]
            
            for selector in video_selectors:
                print(f"Trying selector: {selector}")
                elements = await page.query_selector_all(selector)
                print(f"Found {len(elements)} elements with selector: {selector}")
                
                for i, element in enumerate(elements):
                    # Try different attributes
                    for attr in ["src", "data-src", "data-video-src", "poster"]:
                        src = await element.get_attribute(attr)
                        if src and ("video" in src or "mp4" in src or "webm" in src):
                            print(f"Found video URL in {attr}: {src}")
                            await browser.close()
                            return {
                                "video_url": src,
                                "metadata": ad_metadata
                            }
                    
                    # Try to get video from source element
                    source = await element.query_selector("source")
                    if source:
                        for attr in ["src", "data-src"]:
                            src = await source.get_attribute(attr)
                            if src and ("video" in src or "mp4" in src or "webm" in src):
                                print(f"Found video URL from source {attr}: {src}")
                                await browser.close()
                                return {
                                    "video_url": src,
                                    "metadata": ad_metadata
                                }

            # Check for iframe videos
            iframes = await page.query_selector_all("iframe")
            print(f"Found {len(iframes)} iframes")
            for i, iframe in enumerate(iframes):
                src = await iframe.get_attribute("src")
                print(f"Iframe {i}: {src}")
                if src and ("video" in src or "player" in src):
                    print(f"Found iframe video: {src}")
                    await browser.close()
                    return {
                        "video_url": src,
                        "metadata": ad_metadata
                    }

            # Look for video URLs in page content
            import re
            content = await page.content()
            video_urls = re.findall(r'https?://[^\s"\'<>]+\.(?:mp4|webm|ogg|avi|mov)', content)
            if video_urls:
                print(f"Found video URLs in content: {video_urls}")
                await browser.close()
                return {
                    "video_url": video_urls[0],
                    "metadata": ad_metadata
                }
            
            # Try to find video URLs in JavaScript/JSON data
            video_patterns = [
                r'"video_url":"([^"]+)"',
                r'"src":"([^"]+\.mp4[^"]*)"',
                r'"url":"([^"]+\.mp4[^"]*)"',
                r'video_url["\']:\s*["\']([^"\']+)["\']',
                r'src["\']:\s*["\']([^"\']+\.mp4[^"\']*)["\']'
            ]
            
            for pattern in video_patterns:
                matches = re.findall(pattern, content, re.IGNORECASE)
                if matches:
                    print(f"Found video URLs with pattern {pattern}: {matches}")
                    await browser.close()
                    return {
                        "video_url": matches[0],
                        "metadata": ad_metadata
                    }

            print("No video found with any method")
            await browser.close()
            return None
            
        except Exception as e:
            print(f"Error during scraping: {str(e)}")
            await browser.close()
            return f"Error: {str(e)}"
