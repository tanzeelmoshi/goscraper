import streamlit as st
import requests
import pandas as pd
import re
import smtplib
import time
import sqlite3
import json
import os
from datetime import datetime
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from bs4 import BeautifulSoup
from groq import Groq
from dotenv import load_dotenv
import random
from urllib.parse import urljoin, urlparse
import threading
from concurrent.futures import ThreadPoolExecutor, as_completed
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from webdriver_manager.chrome import ChromeDriverManager
from geopy.geocoders import Nominatim
from selenium.webdriver.chrome.service import Service
import glob
import base64
import asyncio
import aiohttp
from functools import lru_cache
from typing import List, Dict, Optional, Tuple
import logging

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Load environment variables
load_dotenv()

# Global session for connection pooling
_http_session = None
_groq_client = None

def get_http_session():
    """Get or create a global HTTP session for connection pooling"""
    global _http_session
    if _http_session is None:
        _http_session = requests.Session()
        _http_session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36',
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8',
            'Accept-Language': 'en-US,en;q=0.5',
            'Accept-Encoding': 'gzip, deflate',
            'Connection': 'keep-alive',
        })
    return _http_session

def get_groq_client(api_key: str):
    """Get or create a global Groq client"""
    global _groq_client
    if _groq_client is None and api_key:
        _groq_client = Groq(api_key=api_key)
    return _groq_client

# Cache geocoding results
@lru_cache(maxsize=1000)
def geocode_location_cached(location_str: str) -> Optional[str]:
    """Cached version of geocoding to avoid repeated API calls"""
    try:
        if location_str.strip().startswith("@") or re.match(r"^-?\d+\.\d+,-?\d+\.\d+,\d+z$", location_str.strip()):
            return location_str.strip() if location_str.strip().startswith("@") else f"@{location_str.strip()}"
        geolocator = Nominatim(user_agent="goscraper-app")
        loc = geolocator.geocode(location_str)
        if loc:
            return f"@{loc.latitude},{loc.longitude},14z"
        return None
    except Exception as e:
        logger.error(f"Geocoding error: {e}")
        return None

# Page config
st.set_page_config(
    page_title="Goscraper by Moshi Moshi",
    page_icon="logo2.png",
    layout="wide"
)

def get_base64_image(image_path):
    """Get base64 encoded image with caching"""
    try:
        with open(image_path, "rb") as img_file:
            return base64.b64encode(img_file.read()).decode()
    except FileNotFoundError:
        logger.warning(f"Logo file not found: {image_path}")
        return ""

logo_base64 = get_base64_image("logo2.png")

# Add logo and app name at the top using base64
st.markdown(
    f"""
    <div style='display: flex; align-items: center; justify-content: center; margin-bottom: 2rem;'>
        <img src='data:image/png;base64,{logo_base64}' width='60' style='margin-right: 1rem;'>
        <span style='font-size: 2.5rem; color: #1f77b4; font-weight: bold;'>Goscraper by Moshi Moshi</span>
    </div>
    """,
    unsafe_allow_html=True
)

# Custom CSS
st.markdown("""
<style>
.main-header {
    font-size: 2.5rem;
    color: #1f77b4;
    text-align: center;
    margin-bottom: 2rem;
}
.module-header {
    font-size: 1.8rem;
    color: #2e86ab;
    border-bottom: 2px solid #2e86ab;
    padding-bottom: 0.5rem;
    margin: 1.5rem 0;
}
.status-success {
    background-color: #d4edda;
    color: #155724;
    padding: 0.75rem;
    border-radius: 0.25rem;
    border: 1px solid #c3e6cb;
}
.status-error {
    background-color: #f8d7da;
    color: #721c24;
    padding: 0.75rem;
    border-radius: 0.25rem;
    border: 1px solid #f5c6cb;
}
.status-warning {
    background-color: #fff3cd;
    color: #856404;
    padding: 0.75rem;
    border-radius: 0.25rem;
    border: 1px solid #ffeaa7;
}
.loading-spinner {
    display: inline-block;
    width: 20px;
    height: 20px;
    border: 3px solid #f3f3f3;
    border-top: 3px solid #3498db;
    border-radius: 50%;
    animation: spin 1s linear infinite;
}
@keyframes spin {
    0% { transform: rotate(0deg); }
    100% { transform: rotate(360deg); }
}
</style>
""", unsafe_allow_html=True)

# Initialize session state with better structure
if 'scraped_businesses' not in st.session_state:
    st.session_state.scraped_businesses = pd.DataFrame()
if 'email_templates' not in st.session_state:
    st.session_state.email_templates = []
if 'email_log' not in st.session_state:
    st.session_state.email_log = []
if 'cache' not in st.session_state:
    st.session_state.cache = {}

def geocode_location(location_str):
    """Wrapper for cached geocoding"""
    return geocode_location_cached(location_str)

def get_chromedriver_binary_path(driver_dir):
    # Find the actual chromedriver binary in the directory
    if os.path.isfile(driver_dir) and os.access(driver_dir, os.X_OK):
        return driver_dir
    # If it's a directory, look for 'chromedriver' or 'chromedriver-mac-arm64' inside
    for pattern in ["chromedriver*", "*/chromedriver*"]:
        for path in glob.glob(os.path.join(driver_dir, pattern)):
            if os.path.isfile(path) and os.access(path, os.X_OK) and 'THIRD_PARTY' not in path:
                return path
    return None

class BusinessScraper:
    def __init__(self, serpapi_key=None, custom_chromedriver_path=None):
        self.serpapi_key = serpapi_key
        self.custom_chromedriver_path = custom_chromedriver_path
        self.headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36',
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8',
            'Accept-Language': 'en-US,en;q=0.5',
            'Accept-Encoding': 'gzip, deflate',
            'Connection': 'keep-alive',
        }

    def search_google_businesses(self, keyword, location="", max_results=20, method="SerpAPI"):
        if method == "SerpAPI":
            if not self.serpapi_key:
                st.error("SerpAPI key is required for business search.")
                return []
            try:
                businesses = []
                seen = set()
                ll_param = None
                if location:
                    ll_param = geocode_location(location)
                    if not ll_param:
                        st.error(f"Could not geocode location: {location}. Please enter a valid city or coordinates.")
                        return []
                else:
                    ll_param = "@40.7128,-74.0060,14z"  # fallback to NYC
                # Paginate in increments of 20 up to max_results (max 120)
                for offset in range(0, min(max_results, 120), 20):
                    params = {
                        "engine": "google_maps",
                        "q": keyword,
                        "type": "search",
                        "api_key": self.serpapi_key,
                        "hl": "en",
                        "ll": ll_param,
                        "num": 20,
                        "start": offset
                    }
                    params = {k: v for k, v in params.items() if v is not None}
                    response = requests.get("https://serpapi.com/search", params=params, timeout=15)
                    data = response.json()
                    for result in data.get("local_results", []):
                        key = (result.get('title', '').strip().lower(), result.get('website', '').strip().lower())
                        if key in seen:
                            continue
                        seen.add(key)
                        businesses.append({
                            'name': result.get('title', ''),
                            'url': result.get('website', ''),
                            'snippet': result.get('address', ''),
                            'phone': result.get('phone', ''),
                            'email': '',
                            'address': result.get('address', '')
                        })
                    # Stop if we've reached max_results
                    if len(businesses) >= max_results:
                        break
                if not businesses:
                    st.info(f"SerpAPI raw response: {json.dumps(data)[:1000]} ...")
                return businesses[:max_results]
            except Exception as e:
                st.error(f"Error searching businesses with SerpAPI: {str(e)}")
                return []
        elif method == "Selenium":
            try:
                options = Options()
                options.add_argument('--headless')
                options.add_argument('--disable-gpu')
                options.add_argument('--no-sandbox')
                if self.custom_chromedriver_path and self.custom_chromedriver_path.strip():
                    chromedriver_binary = self.custom_chromedriver_path.strip()
                    if not os.path.isfile(chromedriver_binary) or not os.access(chromedriver_binary, os.X_OK):
                        st.error(f"Custom ChromeDriver path is not valid or not executable: {chromedriver_binary}")
                        return []
                else:
                    driver_path = ChromeDriverManager().install()
                    chromedriver_binary = get_chromedriver_binary_path(os.path.dirname(driver_path))
                    if not chromedriver_binary:
                        st.error("Could not find a valid chromedriver binary. Please check your ChromeDriver installation.")
                        return []
                driver = webdriver.Chrome(service=Service(chromedriver_binary), options=options)
                search_query = f"{keyword} {location}".strip().replace(' ', '+')
                url = f"https://www.google.com/maps/search/{search_query}"
                driver.get(url)
                time.sleep(random.uniform(3, 5))
                # Scroll to load more results (more scrolls for higher max_results)
                scrolls = max(3, int(max_results / 20))
                for _ in range(scrolls):
                    driver.execute_script("window.scrollBy(0, 1000);")
                    time.sleep(random.uniform(2, 4))
                soup = BeautifulSoup(driver.page_source, 'html.parser')
                businesses = []
                # Google Maps business cards
                cards = soup.select('div[role="article"]')
                for card in cards[:max_results]:
                    name = card.select_one('div[aria-label]')
                    name = name['aria-label'] if name and name.has_attr('aria-label') else ''
                    website = ''
                    phone = ''
                    address = ''
                    # Try to extract address and phone from card text
                    card_text = card.get_text(separator='\n')
                    address_match = re.search(r'\d+\s+[\w\s,]+(?:Street|St|Avenue|Ave|Road|Rd|Drive|Dr|Lane|Ln|Boulevard|Blvd)', card_text, re.IGNORECASE)
                    if address_match:
                        address = address_match.group(0)
                    phone_match = re.search(r'(\+?\d{1,3}[-.\s]?)?\(?\d{3}\)?[-.\s]?\d{3}[-.\s]?\d{4}', card_text)
                    if phone_match:
                        phone = phone_match.group(0)
                    # Try to find website link
                    for a in card.find_all('a', href=True):
                        if 'http' in a['href'] and 'google.com' not in a['href']:
                            website = a['href']
                            break
                    businesses.append({
                        'name': name,
                        'url': website,
                        'snippet': address,
                        'phone': phone,
                        'email': '',
                        'address': address
                    })
                driver.quit()
                return businesses
            except Exception as e:
                st.error(f"Error searching businesses with Selenium: {str(e)}")
                return []
        else:
            st.error("Invalid scraping method selected.")
            return []

    def extract_contact_info(self, url):
        """Extract contact information from a website"""
        try:
            if not url.startswith(('http://', 'https://')):
                url = 'https://' + url

            response = requests.get(url, headers=self.headers, timeout=15)
            soup = BeautifulSoup(response.content, 'html.parser')
            text = soup.get_text()

            # Extract phone numbers
            phone_pattern = r'(\+?\d{1,3}[-.\s]?)?\(?\d{3}\)?[-.\s]?\d{3}[-.\s]?\d{4}'
            phones = re.findall(phone_pattern, text)
            phones = [phone.strip() for phone in phones if len(re.sub(r'[^\d]', '', phone)) >= 10]

            # Extract email addresses
            email_pattern = r'[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}'
            emails = re.findall(email_pattern, text)
            emails = [email.lower() for email in emails if not any(x in email for x in ['noreply', 'example', 'test']) and '.' in email.split('@')[-1]]

            # Extract address (simplified)
            address_patterns = [
                r'\d+\s+[\w\s,]+(?:Street|St|Avenue|Ave|Road|Rd|Drive|Dr|Lane|Ln|Boulevard|Blvd)',
                r'\d+\s+[\w\s,]+,\s*[\w\s]+,\s*[A-Z]{2}\s+\d{5}'
            ]
            addresses = []
            for pattern in address_patterns:
                matches = re.findall(pattern, text, re.IGNORECASE)
                addresses.extend(matches)

            return {
                'phone': phones[0] if phones else '',
                'email': emails[0] if emails else '',
                'address': addresses[0] if addresses else ''
            }
        except Exception as e:
            return {'phone': '', 'email': '', 'address': ''}

class EmailPersonalizer:
    def __init__(self, groq_api_key):
        self.client = Groq(api_key=groq_api_key) if groq_api_key else None

    def extract_website_context(self, url):
        """Extract comprehensive context from website for email personalization"""
        try:
            if not url.startswith(('http://', 'https://')):
                url = 'https://' + url

            response = requests.get(url, timeout=15)
            soup = BeautifulSoup(response.content, 'html.parser')
            
            # Remove script and style elements
            for script in soup(["script", "style"]):
                script.decompose()
            
            # Extract different sections
            context = {}
            
            # Extract title and meta description
            title = soup.find('title')
            context['title'] = title.text.strip() if title else ""
            
            meta_desc = soup.find('meta', attrs={'name': 'description'})
            context['meta_description'] = meta_desc.get('content', '') if meta_desc else ""
            
            # Extract main content (prioritize main content areas)
            main_content = soup.find('main') or soup.find('div', class_=re.compile(r'(main|content|about)', re.I))
            if main_content:
                context['main_content'] = main_content.get_text()[:1500].strip()
            else:
                context['main_content'] = soup.get_text()[:1500].strip()
            
            # Extract services/products mentioned
            services_keywords = ['service', 'product', 'offer', 'solution', 'specialize', 'expertise']
            text_lower = soup.get_text().lower()
            context['services_mentioned'] = []
            for keyword in services_keywords:
                if keyword in text_lower:
                    # Extract sentences containing these keywords
                    sentences = re.split(r'[.!?]+', soup.get_text())
                    for sentence in sentences:
                        if keyword in sentence.lower() and len(sentence.strip()) > 20:
                            context['services_mentioned'].append(sentence.strip()[:200])
                            break
            
            # Extract contact information already in content
            contact_keywords = ['contact', 'about', 'team', 'founder', 'ceo']
            context['company_info'] = []
            for keyword in contact_keywords:
                sections = soup.find_all(['div', 'section', 'p'], string=re.compile(keyword, re.I))
                for section in sections[:2]:
                    parent_text = section.parent.get_text() if section.parent else section.get_text()
                    if len(parent_text.strip()) > 30:
                        context['company_info'].append(parent_text.strip()[:300])
            
            return context
            
        except Exception as e:
            logger.error(f"Error extracting website context: {e}")
            return {
                'title': '',
                'meta_description': '', 
                'main_content': '',
                'services_mentioned': [],
                'company_info': []
            }

    def analyze_website_content(self, url):
        """Analyze website content for sentiment and business type"""
        try:
            if not self.client:
                st.warning("Groq API key not provided. Using default tone and business type.")
                return {"tone": "professional", "business_type": "general", "content_summary": ""}

            # Extract comprehensive context
            context = self.extract_website_context(url)
            
            # Combine all context for analysis
            full_context = f"""
            Title: {context['title']}
            Description: {context['meta_description']}
            Main Content: {context['main_content']}
            Services: {' | '.join(context['services_mentioned'][:3])}
            Company Info: {' | '.join(context['company_info'][:2])}
            """

            prompt = f"""
            Analyze this website content and provide:
            1. Business tone (professional, casual, modern, traditional, creative, technical)
            2. Business type/industry (be specific, e.g., "digital marketing agency", "restaurant", "law firm")
            3. Brief content summary (2-3 sentences about what they do)
            4. Key services or products they offer
            5. Company personality/brand voice

            Website Content: {full_context[:3000]}

            Respond in JSON format:
            {{
                "tone": "",
                "business_type": "",
                "content_summary": "",
                "key_services": "",
                "brand_personality": ""
            }}
            """

            completion = self.client.chat.completions.create(
                messages=[{"role": "user", "content": prompt}],
                model="llama3-70b-8192",
                temperature=0.3
            )

            result = json.loads(completion.choices[0].message.content)
            return result
        except Exception as e:
            logger.error(f"Groq API error: {str(e)}")
            return {
                "tone": "professional", 
                "business_type": "general", 
                "content_summary": "",
                "key_services": "",
                "brand_personality": ""
            }

    def generate_personalized_email(self, business_name, business_type, tone, template):
        """Generate personalized email using Groq LLM"""
        try:
            if not self.client:
                st.warning("Groq API key not provided. Using default template.")
                return template.replace("{business_name}", business_name)

            prompt = f"""
            Create a personalized email for {business_name}, a {business_type} business with a {tone} tone.

            Base template: {template}

            Make it specific to their industry and tone. Keep it professional but personalized.
            Include their business name naturally in the email.
            """

            completion = self.client.chat.completions.create(
                messages=[{"role": "user", "content": prompt}],
                model="llama3-70b-8192",
                temperature=0.7
            )

            return completion.choices[0].message.content
        except Exception as e:
            st.error(f"Groq API error: {str(e)}")
            return template.replace("{business_name}", business_name)

    def generate_subject_and_body(self, business_name, business_type, context_or_url):
        """Generate email subject and body using comprehensive website context"""
        try:
            if not self.client:
                st.warning("Groq API key not provided. Using default subject and body.")
                subject = f"Partnership Opportunity with {business_name}"
                body = f"Hello {business_name},\n\nWe have an exciting opportunity for your {business_type} business.\n\nBest,\nTanzeel"
                return subject, body

            # Extract context if URL is provided, otherwise use provided context
            if context_or_url.startswith(('http://', 'https://')) or not context_or_url.startswith('{'):
                # It's a URL, extract context
                website_analysis = self.analyze_website_content(context_or_url)
                context_summary = f"""
                Business: {business_name}
                Type: {website_analysis.get('business_type', business_type)}
                Tone: {website_analysis.get('tone', 'professional')}
                Summary: {website_analysis.get('content_summary', '')}
                Services: {website_analysis.get('key_services', '')}
                Brand: {website_analysis.get('brand_personality', '')}
                """
            else:
                # It's already context text
                context_summary = f"Business: {business_name}\nType: {business_type}\nContext: {context_or_url}"

            # Enhanced prompt for Tanzeel at Moshi Moshi
            tanzeel_context = """
            You are Tanzeel, a sales professional at Moshi Moshi, a leading branding company in Bangalore with 10+ years of expertise in:
            - Brand Strategy & Identity Design
            - Digital Marketing & Social Media
            - Website Development & UX/UI Design
            - Brand Consultancy & Positioning
            - Complete Brand Transformation

            Moshi Moshi has helped 500+ businesses across India transform their brand presence and achieve measurable growth.
            """

            prompt = f"""
            {tanzeel_context}

            Based on the business information below, write a personalized cold email that:
            1. Shows you've researched their business (mention specific details)
            2. Explains how Moshi Moshi's branding expertise can benefit them specifically
            3. Includes a clear, compelling subject line
            4. Uses a warm but professional tone
            5. Has a clear call-to-action
            6. Keeps the email concise (under 150 words)

            Business Information:
            {context_summary}

            Write the email from Tanzeel's perspective, mentioning Moshi Moshi's relevant services that would benefit this specific business type.

            Respond ONLY in JSON format with keys 'subject' and 'body'. No other text.
            
            Example structure:
            {{
                "subject": "Transform [Business Name]'s Brand Presence - Moshi Moshi",
                "body": "Hi [Name],\\n\\nI came across [specific detail about their business]...\\n\\nAt Moshi Moshi, we've helped [relevant example]...\\n\\nWould you be open to a 15-minute call to discuss how we could help [specific benefit]?\\n\\nBest regards,\\nTanzeel\\nMoshi Moshi"
            }}
            """

            completion = self.client.chat.completions.create(
                messages=[{"role": "user", "content": prompt}],
                model="llama3-70b-8192",
                temperature=0.7
            )
            
            raw_response = completion.choices[0].message.content
            
            try:
                result = json.loads(raw_response)
                subject = result.get('subject', f"Brand Growth Opportunity for {business_name}")
                body = result.get('body', f"Hello {business_name},\n\nI hope this email finds you well. At Moshi Moshi, we specialize in helping {business_type} businesses transform their brand presence.\n\nWould you be interested in a brief conversation about how we could help accelerate your growth?\n\nBest regards,\nTanzeel\nMoshi Moshi")
                
                # Clean up any escape characters in the response
                subject = subject.replace('\\n', ' ').replace('\\', '').strip()
                body = body.replace('\\n', '\n').replace('\\', '').strip()
                
                return subject, body
                
            except json.JSONDecodeError:
                # Fallback: extract using regex
                import re
                subject_match = re.search(r'"subject"\s*:\s*"(.*?)"\s*,', raw_response, re.DOTALL)
                body_match = re.search(r'"body"\s*:\s*"(.*?)"\s*}', raw_response, re.DOTALL)
                
                if subject_match and body_match:
                    subject = subject_match.group(1).strip().replace('\\n', ' ').replace('\\', '')
                    body = body_match.group(1).strip().replace('\\n', '\n').replace('\\', '')
                else:
                    subject = f"Brand Growth Opportunity for {business_name}"
                    body = f"Hello {business_name},\n\nI hope this email finds you well. At Moshi Moshi, we specialize in helping {business_type} businesses transform their brand presence.\n\nWould you be interested in a brief conversation about how we could help accelerate your growth?\n\nBest regards,\nTanzeel\nMoshi Moshi"
                
                logger.warning(f"JSON parsing failed, used regex fallback. Raw response: {raw_response[:200]}...")
                return subject, body
                
        except Exception as e:
            logger.error(f"Error generating email: {str(e)}")
            subject = f"Brand Growth Opportunity for {business_name}"
            body = f"Hello {business_name},\n\nI hope this email finds you well. At Moshi Moshi, we specialize in helping {business_type} businesses transform their brand presence.\n\nWould you be interested in a brief conversation about how we could help accelerate your growth?\n\nBest regards,\nTanzeel\nMoshi Moshi"
            return subject, body

class EnhancedWorkflow:
    """Enhanced workflow that combines scraping, email extraction, context analysis, and email generation"""
    
    def __init__(self, scraper, email_scraper, personalizer):
        self.scraper = scraper
        self.email_scraper = email_scraper
        self.personalizer = personalizer
    
    def process_business_complete(self, business_data):
        """Complete processing pipeline for a business: extract emails + context + generate emails"""
        try:
            name = business_data.get('name', '')
            url = business_data.get('url', '')
            
            if not url:
                return {
                    **business_data,
                    'email': '',
                    'context_analysis': {},
                    'email_subject': '',
                    'email_body': '',
                    'processing_status': 'NO_URL'
                }
            
            # Step 1: Extract emails
            emails, email_status = self.email_scraper.scrape_emails(url)
            extracted_email = emails[0] if emails else ''
            
            # Step 2: Extract and analyze context
            context_analysis = self.personalizer.analyze_website_content(url)
            
            # Step 3: Generate personalized email
            if extracted_email:  # Only generate email if we found an email address
                subject, body = self.personalizer.generate_subject_and_body(
                    name, 
                    context_analysis.get('business_type', 'business'),
                    url
                )
            else:
                subject, body = '', ''
            
            return {
                **business_data,
                'email': extracted_email,
                'email_status': email_status,
                'context_analysis': context_analysis,
                'email_subject': subject,
                'email_body': body,
                'processing_status': 'COMPLETE' if extracted_email else 'NO_EMAIL'
            }
            
        except Exception as e:
            logger.error(f"Error processing business {business_data.get('name', 'Unknown')}: {e}")
            return {
                **business_data,
                'email': '',
                'context_analysis': {},
                'email_subject': '',
                'email_body': '',
                'processing_status': f'ERROR: {str(e)[:50]}'
            }
    
    def process_businesses_batch(self, businesses_list, progress_callback=None):
        """Process multiple businesses with progress tracking"""
        results = []
        total = len(businesses_list)
        
        for i, business in enumerate(businesses_list):
            if progress_callback:
                progress_callback(i, total, f"Processing {business.get('name', 'Unknown')}...")
            
            result = self.process_business_complete(business)
            results.append(result)
            
            # Add small delay to be respectful to websites
            time.sleep(random.uniform(1, 3))
        
        return results

def create_enhanced_workflow(serpapi_key=None, groq_api_key=None, custom_chromedriver_path=None):
    """Factory function to create an enhanced workflow instance"""
    scraper = BusinessScraper(serpapi_key=serpapi_key, custom_chromedriver_path=custom_chromedriver_path)
    email_scraper = EmailScraper(timeout=15, max_emails=5)
    personalizer = EmailPersonalizer(groq_api_key)
    
    return EnhancedWorkflow(scraper, email_scraper, personalizer)

class EmailSender:
    def __init__(self, smtp_server, smtp_port, email, password):
        self.smtp_server = smtp_server
        self.smtp_port = smtp_port
        self.email = email
        self.password = password

    def send_email(self, to_email, subject, body):
        """Send email via SMTP"""
        try:
            msg = MIMEMultipart()
            msg['From'] = self.email
            msg['To'] = to_email
            msg['Subject'] = subject

            msg.attach(MIMEText(body, 'plain'))

            server = smtplib.SMTP(self.smtp_server, self.smtp_port)
            server.starttls()
            server.login(self.email, self.password)
            server.send_message(msg)
            server.quit()

            return True, "Email sent successfully"
        except Exception as e:
            st.error(f"SMTP error: {str(e)}")
            return False, str(e)
    def __init__(self, smtp_server, smtp_port, email, password):
        self.smtp_server = smtp_server
        self.smtp_port = smtp_port
        self.email = email
        self.password = password

    def send_email(self, to_email, subject, body):
        """Send email via SMTP"""
        try:
            msg = MIMEMultipart()
            msg['From'] = self.email
            msg['To'] = to_email
            msg['Subject'] = subject

            msg.attach(MIMEText(body, 'plain'))

            server = smtplib.SMTP(self.smtp_server, self.smtp_port)
            server.starttls()
            server.login(self.email, self.password)
            server.send_message(msg)
            server.quit()

            return True, "Email sent successfully"
        except Exception as e:
            st.error(f"SMTP error: {str(e)}")
            return False, str(e)

# --- Add EmailScraper class for robust email extraction ---
import re
import time
import requests
from urllib.parse import urljoin, urlparse
from bs4 import BeautifulSoup

class EmailScraper:
    def __init__(self, timeout=15, max_emails=10):
        self.timeout = timeout
        self.max_emails = max_emails
        self.email_pattern = re.compile(r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b')
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36',
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8',
            'Accept-Language': 'en-US,en;q=0.5',
            'Accept-Encoding': 'gzip, deflate',
            'Connection': 'keep-alive',
            'Upgrade-Insecure-Requests': '1',
        })

    def normalize_url(self, url):
        if url and not url.startswith(('http://', 'https://')):
            url = 'https://' + url
        return url

    def is_valid_url(self, url):
        try:
            parsed = urlparse(url)
            return all([parsed.scheme, parsed.netloc])
        except Exception:
            return False

    def extract_emails_from_text(self, text):
        if not text:
            return []
        emails = self.email_pattern.findall(text)
        valid_emails = []
        for email in emails:
            email = email.lower().strip()
            if not any(email.endswith(ext) for ext in ['.png', '.jpg', '.jpeg', '.gif', '.svg', '.ico']):
                if '@' in email and '.' in email.split('@')[1]:
                    valid_emails.append(email)
        unique_emails = list(set(valid_emails))[:self.max_emails]
        return unique_emails

    def scrape_emails(self, url):
        """Scrape emails from homepage and contact page(s) if found."""
        try:
            url = self.normalize_url(url)
            if not self.is_valid_url(url):
                return [], "INVALID_URL"
            all_emails = set()
            # 1. Scrape homepage
            try:
                response = self.session.get(url, timeout=self.timeout, allow_redirects=True)
                response.raise_for_status()
                soup = BeautifulSoup(response.content, 'html.parser')
                all_emails.update(self.extract_emails_from_text(soup.get_text()))
                # 2. Find and scrape contact page(s)
                contact_links = []
                for a in soup.find_all('a', href=True):
                    href = a['href'].lower()
                    text = a.get_text().lower()
                    if 'contact' in href or 'contact' in text:
                        full_url = urljoin(url, a['href'])
                        if self.is_valid_url(full_url):
                            contact_links.append(full_url)
                # Deduplicate contact links
                contact_links = list(set(contact_links))
                for contact_url in contact_links:
                    try:
                        time.sleep(1)  # Be polite
                        resp = self.session.get(contact_url, timeout=self.timeout, allow_redirects=True)
                        resp.raise_for_status()
                        contact_soup = BeautifulSoup(resp.content, 'html.parser')
                        all_emails.update(self.extract_emails_from_text(contact_soup.get_text()))
                    except Exception:
                        continue
            except Exception:
                pass
            emails = list(all_emails)[:self.max_emails]
            if emails:
                return emails, "SUCCESS"
            else:
                return [], "NOT_FOUND"
        except requests.exceptions.Timeout:
            return [], "TIMEOUT"
        except requests.exceptions.ConnectionError:
            return [], "CONNECTION_ERROR"
        except requests.exceptions.HTTPError as e:
            return [], f"HTTP_ERROR_{e.response.status_code}"
        except Exception as e:
            return [], f"ERROR_{str(e)[:50]}"

def main():
    # Header already set above

    # Sidebar configuration
    st.sidebar.header("⚙️ Configuration")

    # API Configuration (single entry)
    st.sidebar.subheader("Groq API Settings")
    groq_api_key = st.sidebar.text_input("Groq API Key", type="password", value=os.getenv("GROQ_API_KEY", ""))

    def check_groq_api_status(api_key):
        try:
            from groq import Groq
            client = Groq(api_key=api_key)
            # Use a simple prompt to test
            completion = client.chat.completions.create(
                messages=[{"role": "user", "content": "Say hello!"}],
                model="llama3-70b-8192",
                temperature=0.1
            )
            return True, completion.choices[0].message.content[:100]
        except Exception as e:
            return False, str(e)

    if st.sidebar.button("Check Groq API Status"):
        if not groq_api_key:
            st.sidebar.error("Please enter your Groq API key above.")
        else:
            with st.sidebar:
                with st.spinner("Checking Groq API status..."):
                    ok, msg = check_groq_api_status(groq_api_key)
                    if ok:
                        st.success(f"Groq API is working! Response: {msg}")
                    else:
                        st.error(f"Groq API error: {msg}")

    # Add SerpAPI key to sidebar
    st.sidebar.subheader("SerpAPI Settings")
    serpapi_key = st.sidebar.text_input("SerpAPI API Key", type="password", value=os.getenv("SERPAPI_KEY", ""))

    # SMTP Configuration
    st.sidebar.subheader("SMTP Settings")
    smtp_server = st.sidebar.text_input("SMTP Server", value="smtp.gmail.com")
    smtp_port = st.sidebar.number_input("SMTP Port", value=587)
    email_user = st.sidebar.text_input("Email", value="")
    email_password = st.sidebar.text_input("Email Password", type="password", value="")

    # Add scraping method toggle to sidebar
    st.sidebar.subheader("Scraping Method")
    scraping_method = st.sidebar.selectbox("Choose scraping method", ["SerpAPI", "Selenium"], index=0)

    # In sidebar, add location input
    st.sidebar.subheader("Location Settings")
    location_input = st.sidebar.text_input("Location (city, or lat,lng,zoom)", value="New York, NY")

    # In sidebar, add custom ChromeDriver path field
    st.sidebar.subheader("Selenium Advanced")
    custom_chromedriver_path = st.sidebar.text_input("Custom ChromeDriver Path (optional)", value="")

    # Main tabs
    tab1, tab2, tab3, tab4 = st.tabs(["🔍 Business Scraping", "🌐 Email Scraper using Websites", "🧠 Email Personalizer", "📬 Email Sender"])

    # Tab 1: Business Scraping
    with tab1:
        st.markdown('<h2 class="module-header">🧩 Module 1: Keyword-Based Business Scraping (Goscraper)</h2>', unsafe_allow_html=True)

        col1, col2 = st.columns([2, 1])
        with col1:
            keyword = st.text_input("Enter keyword (e.g., 'Digital marketing agency in Bangalore')", 
                                   value="restaurants in Mumbai")
        with col2:
            max_results = st.number_input("Max Results", min_value=5, max_value=120, value=120)

        if st.button("🔍 Search Businesses"):
            if not serpapi_key and scraping_method == "SerpAPI":
                st.error("Please provide your SerpAPI key in the sidebar.")
            elif not keyword or len(keyword.strip()) < 3:
                st.error("Please enter a valid keyword (at least 3 characters).")
            elif scraping_method == "SerpAPI" and not location_input.strip():
                st.error("Please enter a location (city or lat,lng,zoom) for SerpAPI scraping.")
            else:
                with st.spinner("Searching for businesses..."):
                    # Create enhanced workflow
                    enhanced_workflow = create_enhanced_workflow(
                        serpapi_key=serpapi_key,
                        groq_api_key=groq_api_key,
                        custom_chromedriver_path=custom_chromedriver_path
                    )
                    
                    # Step 1: Search for businesses
                    scraper = BusinessScraper(serpapi_key=serpapi_key, custom_chromedriver_path=custom_chromedriver_path)
                    businesses = scraper.search_google_businesses(keyword, location=location_input, max_results=max_results, method=scraping_method)
                    
                    if businesses:
                        st.success(f"Found {len(businesses)} businesses! Now extracting emails and generating personalized content...")
                        
                        # Step 2: Process each business completely (emails + context + email generation)
                        progress_bar = st.progress(0)
                        status_text = st.empty()
                        
                        def update_progress(current, total, message):
                            progress_bar.progress(current / total)
                            status_text.text(message)
                        
                        # Use enhanced workflow to process all businesses
                        processed_businesses = enhanced_workflow.process_businesses_batch(
                            businesses, 
                            progress_callback=update_progress
                        )
                        
                        # Convert to DataFrame and store
                        df_results = pd.DataFrame(processed_businesses)
                        
                        # Organize columns for better display
                        display_columns = [
                            'name', 'url', 'email', 'phone', 'address',
                            'email_subject', 'email_body', 'processing_status'
                        ]
                        
                        # Add context analysis columns if they exist
                        if 'context_analysis' in df_results.columns:
                            df_results['business_type'] = df_results['context_analysis'].apply(
                                lambda x: x.get('business_type', '') if isinstance(x, dict) else ''
                            )
                            df_results['tone'] = df_results['context_analysis'].apply(
                                lambda x: x.get('tone', '') if isinstance(x, dict) else ''
                            )
                            df_results['services'] = df_results['context_analysis'].apply(
                                lambda x: x.get('key_services', '') if isinstance(x, dict) else ''
                            )
                            display_columns.extend(['business_type', 'tone', 'services'])
                        
                        # Store in session state
                        st.session_state.scraped_businesses = df_results
                        
                        # Display results
                        progress_bar.progress(1.0)
                        status_text.text("Complete!")
                        
                        # Show summary statistics
                        emails_found = len(df_results[df_results['email'] != ''])
                        emails_generated = len(df_results[df_results['email_subject'] != ''])
                        
                        col1, col2, col3, col4 = st.columns(4)
                        with col1:
                            st.metric("Businesses Found", len(df_results))
                        with col2:
                            st.metric("Emails Extracted", emails_found)
                        with col3:
                            st.metric("Emails Generated", emails_generated)
                        with col4:
                            success_rate = f"{(emails_found/len(df_results)*100):.1f}%" if len(df_results) > 0 else "0%"
                            st.metric("Success Rate", success_rate)
                        
                        # Display the processed data
                        st.subheader("📊 Processed Business Data")
                        
                        # Filter options
                        show_filter = st.selectbox(
                            "Filter results:", 
                            ["All Results", "With Emails Only", "Email Generation Ready"]
                        )
                        
                        if show_filter == "With Emails Only":
                            filtered_df = df_results[df_results['email'] != '']
                        elif show_filter == "Email Generation Ready":
                            filtered_df = df_results[(df_results['email'] != '') & (df_results['email_subject'] != '')]
                        else:
                            filtered_df = df_results
                        
                        # Display columns for the table
                        table_columns = [col for col in display_columns if col in filtered_df.columns]
                        st.dataframe(filtered_df[table_columns], use_container_width=True)
                        
                        # Download options
                        if not filtered_df.empty:
                            col1, col2 = st.columns(2)
                            with col1:
                                # CSV download for all data
                                csv_all = df_results.to_csv(index=False)
                                st.download_button(
                                    label="💾 Download Complete Data (CSV)",
                                    data=csv_all,
                                    file_name=f"complete_business_data_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv",
                                    mime="text/csv"
                                )
                            
                            with col2:
                                # CSV download for email-ready data
                                email_ready = df_results[(df_results['email'] != '') & (df_results['email_subject'] != '')]
                                if not email_ready.empty:
                                    email_columns = ['name', 'email', 'email_subject', 'email_body', 'url', 'business_type']
                                    email_csv = email_ready[[col for col in email_columns if col in email_ready.columns]].to_csv(index=False)
                                    st.download_button(
                                        label="📧 Download Email-Ready Data (CSV)",
                                        data=email_csv,
                                        file_name=f"email_ready_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv",
                                        mime="text/csv"
                                    )
                    else:
                        st.warning("No businesses found. Try a different keyword or location.")
                        if scraping_method == "SerpAPI":
                            st.info("If you expected results, check your SerpAPI key, quota, and location format. Example location: 'New York, NY' or '@40.7128,-74.0060,14z'")

    # Tab 2: Website Scraper
    with tab2:
        st.markdown('<h2 class="module-header">🔍 Module 2: Website Scraper (Goscraper)</h2>', unsafe_allow_html=True)

        if st.session_state.scraped_businesses.empty:
            st.info("No business data found. Upload a CSV to get started!")
            uploaded_file = st.file_uploader("Upload CSV with company data", type=["csv"])
            if uploaded_file is not None:
                df_uploaded = pd.read_csv(uploaded_file)
                st.write("Preview:", df_uploaded.head())
                website_col = st.selectbox("Select the website column", df_uploaded.columns)
                company_col = st.selectbox("Select the company name column", df_uploaded.columns)

                # Step 1: Enhanced scraping and email generation
                if st.button("🚀 Complete Processing: Extract Emails + Generate Content"):
                    if not groq_api_key:
                        st.error("Please provide your Groq API key in the sidebar for content generation.")
                    else:
                        # Create enhanced workflow
                        enhanced_workflow = create_enhanced_workflow(
                            groq_api_key=groq_api_key
                        )
                        
                        results = []
                        progress_bar = st.progress(0)
                        status_text = st.empty()
                        
                        for i, row in df_uploaded.iterrows():
                            company = str(row[company_col])
                            website = str(row[website_col])
                            
                            status_text.text(f"Processing {company}...")
                            
                            # Create business data structure
                            business_data = {
                                'name': company,
                                'url': website,
                                'phone': '',
                                'address': ''
                            }
                            
                            # Process with enhanced workflow
                            processed = enhanced_workflow.process_business_complete(business_data)
                            
                            results.append({
                                'company': company,
                                'website': website,
                                'email': processed['email'],
                                'business_type': processed['context_analysis'].get('business_type', ''),
                                'tone': processed['context_analysis'].get('tone', ''),
                                'services': processed['context_analysis'].get('key_services', ''),
                                'subject': processed['email_subject'],
                                'body': processed['email_body'],
                                'status': processed['processing_status']
                            })
                            
                            progress_bar.progress((i + 1) / len(df_uploaded))
                            time.sleep(random.uniform(1, 2))  # Be respectful to websites
                        
                        if results:
                            df_results = pd.DataFrame(results)
                            st.session_state.tab2_complete = df_results
                            
                            # Show summary
                            emails_found = len(df_results[df_results['email'] != ''])
                            content_generated = len(df_results[df_results['subject'] != ''])
                            
                            col1, col2, col3 = st.columns(3)
                            with col1:
                                st.metric("Companies Processed", len(df_results))
                            with col2:
                                st.metric("Emails Found", emails_found)
                            with col3:
                                st.metric("Content Generated", content_generated)
                            
                            st.success(f"✅ Complete processing finished!")
                            st.dataframe(df_results)
                            
                            # Download complete results
                            csv_complete = df_results.to_csv(index=False)
                            st.download_button(
                                label="💾 Download Complete Results (CSV)",
                                data=csv_complete,
                                file_name=f"complete_processing_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv",
                                mime="text/csv"
                            )
                
                # Legacy: Separate step processing (kept for backward compatibility)
                st.markdown("---")
                st.subheader("📋 Step-by-Step Processing (Legacy)")
                
                # Step 1: Scrape emails only
                if st.button("🔍 Scrape Emails from Websites"):
                    email_scraper = EmailScraper(timeout=15, max_emails=5)
                    results = []
                    progress_bar = st.progress(0)
                    for i, row in df_uploaded.iterrows():
                        company = str(row[company_col])
                        website = str(row[website_col])
                        emails, status = email_scraper.scrape_emails(website)
                        email = emails[0] if emails else ''
                        results.append({
                            'company': company,
                            'website': website,
                            'email': email
                        })
                        progress_bar.progress((i + 1) / len(df_uploaded))
                    df_emails = pd.DataFrame(results)
                    st.session_state.tab2_emails = df_emails
                    st.success(f"Fetched emails for {len(df_emails)} companies!")
                    st.dataframe(df_emails)

                # Step 2: Generate subject/body for rows with emails
                if 'tab2_emails' in st.session_state and not st.session_state.tab2_emails.empty:
                    if st.button("✉️ Generate Email Subject & Body for Rows with Emails"):
                        if not groq_api_key:
                            st.error("Please provide your Groq API key in the sidebar.")
                        else:
                            personalizer = EmailPersonalizer(groq_api_key)
                            results = []
                            df_emails = st.session_state.tab2_emails
                            progress_bar = st.progress(0)
                            for i, row in df_emails.iterrows():
                                company = row['company']
                                website = row['website']
                                email = row['email']
                                if email:
                                    subject, body = personalizer.generate_subject_and_body(company, 'business', website)
                                    results.append({
                                        'company': company,
                                        'website': website,
                                        'email': email,
                                        'subject': subject,
                                        'body': body
                                    })
                                progress_bar.progress((i + 1) / len(df_emails))
                            if results:
                                df_results = pd.DataFrame(results)
                                # Rename 'company' column for CSV
                                df_results = df_results.rename(columns={'company': 'company (company name)'})
                                st.success(f"Generated subject & body for {len(df_results)} companies with emails!")
                                st.dataframe(df_results)
                                # Debug: Show types and sample values
                                st.write('DEBUG: DataFrame types:', df_results.dtypes)
                                st.write('DEBUG: Sample row:', df_results.head(1))
                                # Ensure subject/body are plain text (robust extraction)
                                import re
                                def extract_subject(val):
                                    if isinstance(val, str):
                                        match = re.search(r'"subject"\s*:\s*"(.*?)"\s*,', val, re.DOTALL)
                                        if match:
                                            return match.group(1).strip()
                                    return val
                                def extract_body(val):
                                    if isinstance(val, str):
                                        match = re.search(r'"body"\s*:\s*"(.*?)"\s*}', val, re.DOTALL)
                                        if match:
                                            return match.group(1).strip()
                                    return val
                                df_results['subject'] = df_results['subject'].apply(extract_subject)
                                df_results['body'] = df_results['body'].apply(extract_body)
                                st.write('DEBUG: Cleaned DataFrame sample:', df_results.head(1))
                                # Ensure correct column order for CSV
                                csv = df_results[['email', 'company (company name)', 'website', 'subject', 'body']].to_csv(index=False)
                                st.download_button(
                                    label="💾 Download Results CSV",
                                    data=csv,
                                    file_name=f"emails_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv",
                                    mime="text/csv"
                                )
                            else:
                                st.warning("No emails found to generate content.")
        else:
            st.info(f"Found {len(st.session_state.scraped_businesses)} businesses to scrape.")
            # Add button to re-scrape emails using EmailScraper
            if st.button("🔄 Re-scrape Emails from Websites"):
                email_scraper = EmailScraper(timeout=15, max_emails=5)
                progress_bar = st.progress(0)
                status_text = st.empty()
                updated_businesses = []
                for i, business in st.session_state.scraped_businesses.iterrows():
                    if business.get('url'):
                        status_text.text(f"Re-scraping {business['name']} for email...")
                        emails, status = email_scraper.scrape_emails(business['url'])
                        if emails:
                            business['email'] = emails[0]
                        else:
                            business['email'] = ''
                        time.sleep(random.uniform(1, 2))
                    updated_businesses.append(business)
                    progress_bar.progress((i + 1) / len(st.session_state.scraped_businesses))
                st.session_state.scraped_businesses = pd.DataFrame(updated_businesses)
                st.success(f"Re-scraped emails for {len(updated_businesses)} businesses!")
                st.dataframe(st.session_state.scraped_businesses)
            else:
                st.success("Contact information is now automatically extracted after business scraping! Check Tab 1 for results.")
                st.dataframe(st.session_state.scraped_businesses)

    # Tab 3: Email Personalizer
    with tab3:
        st.markdown('<h2 class="module-header">🧠 Module 3: Email Personalizer (Goscraper)</h2>', unsafe_allow_html=True)

        # New: Allow CSV upload for email generation
        uploaded_csv = st.file_uploader("Upload CSV with company name and website to generate emails", type=["csv"], key="personalizer_csv")
        if uploaded_csv is not None:
            df_uploaded = pd.read_csv(uploaded_csv)
            st.write("Preview:", df_uploaded.head())
            email_col = st.selectbox("Select the email column", df_uploaded.columns, key="personalizer_email_col")
            company_col = st.selectbox("Select the company name column", df_uploaded.columns, key="personalizer_company_col")
            content_col = st.selectbox("Select the content/context column", df_uploaded.columns, key="personalizer_content_col")
            st.info("Only rows with an email will be processed. The content column will be used as context for the LLM.")
            if st.button("🧠 Generate Email Subject & Body for Uploaded CSV"):
                if not groq_api_key:
                    st.error("Please provide your Groq API key in the sidebar.")
                else:
                    personalizer = EmailPersonalizer(groq_api_key)
                    results = []
                    progress_bar = st.progress(0)
                    # Only process rows with a non-empty email
                    df_filtered = df_uploaded[df_uploaded[email_col].notnull() & (df_uploaded[email_col].astype(str).str.strip() != '')]
                    for i, row in df_filtered.iterrows():
                        email = str(row[email_col])
                        company = str(row[company_col])
                        content = str(row[content_col])
                        subject, body = personalizer.generate_subject_and_body(company, 'business', content)
                        results.append({
                            'email': email,
                            'company (company name)': company,
                            'content': content,
                            'subject': subject,
                            'body': body
                        })
                        if len(df_filtered) > 0:
                            progress_bar.progress(min((i + 1) / len(df_filtered), 1.0))
                    df_results = pd.DataFrame(results)
                    st.success(f"Generated subject & body for {len(df_results)} companies with emails!")
                    st.dataframe(df_results)
                    csv = df_results[['email', 'company (company name)', 'content', 'subject', 'body']].to_csv(index=False)
                    st.download_button(
                        label="💾 Download Results CSV",
                        data=csv,
                        file_name=f"personalized_emails_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv",
                        mime="text/csv"
                    )
        if groq_api_key:
            personalizer = EmailPersonalizer(groq_api_key)

            # Email template section
            st.subheader("📝 Email Template")
            default_template = """Subject: Partnership Opportunity with {business_name}

Dear {business_name} Team,

I hope this email finds you well. I came across your business and was impressed by your work in the industry.

I believe there might be an opportunity for us to collaborate and help grow your business.

Would you be interested in a brief conversation to explore potential synergies?

Best regards,
[Your Name]"""

            email_template = st.text_area("Email Template", value=default_template, height=200)

            if not st.session_state.scraped_businesses.empty:
                st.subheader("🎯 Generate Personalized Emails")

                if st.button("🧠 Analyze & Personalize"):
                    progress_bar = st.progress(0)
                    status_text = st.empty()

                    personalized_emails = []
                    for i, business in st.session_state.scraped_businesses.iterrows():
                        if not business.get('url'):
                            st.warning(f"Skipping {business['name']} (no website URL found)")
                            continue
                        status_text.text(f"Analyzing {business['name']}...")
                        progress_bar.progress((i + 1) / len(st.session_state.scraped_businesses))

                        # Analyze website
                        analysis = personalizer.analyze_website_content(business['url'])

                        # Generate personalized email
                        personalized = personalizer.generate_personalized_email(
                            business['name'], 
                            analysis['business_type'], 
                            analysis['tone'], 
                            email_template
                        )

                        personalized_emails.append({
                            'business': business['name'],
                            'email': business.get('email', ''),
                            'personalized_content': personalized,
                            'tone': analysis['tone'],
                            'business_type': analysis['business_type']
                        })

                        time.sleep(1)  # Rate limiting

                    if not personalized_emails:
                        st.warning("No personalized emails generated. Check your business data.")
                    else:
                        st.session_state.personalized_emails = personalized_emails
                        st.success("Emails personalized!")

                        # Display personalized emails
                        for email_data in personalized_emails:
                            with st.expander(f"📧 {email_data['business']}"):
                                st.write(f"**Tone:** {email_data['tone']}")
                                st.write(f"**Business Type:** {email_data['business_type']}")
                                st.text_area("Personalized Email", value=email_data['personalized_content'], 
                                           height=200, key=f"email_{email_data['business']}")
            else:
                st.warning("Please scrape businesses first.")
        else:
            st.error("Please provide Groq API key in the sidebar.")

    # Tab 4: Email Sender
    with tab4:
        st.markdown('<h2 class="module-header">📬 Module 4: SMTP Email Sender (Goscraper)</h2>', unsafe_allow_html=True)

        # Allow CSV upload for email sending
        uploaded_email_file = st.file_uploader("Upload CSV with email, company name, website, subject, body", type=["csv"], key="email_sender_csv")
        email_data_df = None
        if uploaded_email_file is not None:
            email_data_df = pd.read_csv(uploaded_email_file)
            st.success(f"Loaded {len(email_data_df)} rows from uploaded CSV!")
            st.dataframe(email_data_df)
        elif hasattr(st.session_state, 'personalized_emails'):
            st.subheader("📧 Ready to Send")
            # Use existing personalized_emails logic
            valid_emails = [email for email in st.session_state.personalized_emails if email.get('email') and '@' in email['email']]
            if valid_emails:
                email_data_df = pd.DataFrame(valid_emails)
                st.dataframe(email_data_df)

        if email_data_df is not None and not email_data_df.empty:
            # Email configuration
            col1, col2 = st.columns(2)
            with col1:
                sender_name = st.text_input("Sender Name", value="Tanzeel")
            with col2:
                delay_between_emails = st.slider("Delay between emails (seconds)", 1, 30, 5)

            # Select emails to send
            if 'company (company name)' in email_data_df.columns:
                company_col = 'company (company name)'
            elif 'company' in email_data_df.columns:
                company_col = 'company'
            else:
                company_col = email_data_df.columns[0]
            if 'email' in email_data_df.columns:
                email_col = 'email'
            else:
                email_col = email_data_df.columns[2]
            selected_businesses = st.multiselect(
                "Select businesses to email:",
                email_data_df[company_col],
                default=email_data_df[company_col][:3]
            )

            if st.button("📬 Send Emails") and email_user and email_password:
                if selected_businesses:
                    sender = EmailSender(smtp_server, smtp_port, email_user, email_password)
                    progress_bar = st.progress(0)
                    status_text = st.empty()
                    sent_count = 0
                    failed_count = 0
                    for i, row in email_data_df.iterrows():
                        if row[company_col] in selected_businesses and row[email_col]:
                            status_text.text(f"Sending to {row[company_col]}...")
                            subject = row['subject'] if 'subject' in row else f"Partnership Opportunity with {row[company_col]}"
                            body = row['body'] if 'body' in row else ''
                            success, message = sender.send_email(
                                row[email_col],
                                subject,
                                body.replace('[Your Name]', sender_name)
                            )
                            if success:
                                sent_count += 1
                                st.success(f"✅ Sent to {row[company_col]}")
                            else:
                                failed_count += 1
                                st.error(f"❌ Failed to send to {row[company_col]}: {message}")
                            # Log the email
                            st.session_state.email_log.append({
                                'timestamp': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
                                'business': row[company_col],
                                'email': row[email_col],
                                'status': 'Sent' if success else 'Failed',
                                'message': message
                            })
                            progress_bar.progress((i + 1) / len(selected_businesses))
                            time.sleep(delay_between_emails)
                    st.success(f"📊 Email campaign completed! Sent: {sent_count}, Failed: {failed_count}")
                else:
                    st.warning("Please select businesses to email.")
            elif not email_user or not email_password:
                st.error("Please configure SMTP settings in the sidebar.")
        else:
            st.warning("Please upload a CSV or generate personalized emails first.")

    # Sidebar: Additional Features
    st.sidebar.markdown("---")
    st.sidebar.subheader("📊 Additional Features")

    # Download results
    if not st.session_state.scraped_businesses.empty:
        csv = st.session_state.scraped_businesses.to_csv(index=False)
        st.sidebar.download_button(
            label="💾 Download Business Data (CSV)",
            data=csv,
            file_name=f"businesses_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv",
            mime="text/csv"
        )

    # Email log
    if st.session_state.email_log:
        if st.sidebar.button("📋 Show Email Log"):
            st.subheader("📋 Email Sending Log")
            log_df = pd.DataFrame(st.session_state.email_log)
            st.dataframe(log_df)

    # Clear data
    if st.sidebar.button("🗑️ Clear All Data"):
        st.session_state.scraped_businesses = pd.DataFrame()
        st.session_state.email_log = []
        if hasattr(st.session_state, 'personalized_emails'):
            delattr(st.session_state, 'personalized_emails')
        st.sidebar.success("Data cleared!")

    # Add custom footer
    st.markdown(
        """
        <style>
        .footer {
            position: fixed;
            left: 0;
            bottom: 0;
            width: 100%;
            background: #f8f9fa;
            color: #1f77b4;
            text-align: center;
            padding: 0.5rem 0;
            font-size: 1.1rem;
            border-top: 1px solid #e0e0e0;
            z-index: 100;
        }
        </style>
        <div class='footer'>
            Powered by Moshi Moshi | © 2025 Goscraper
        </div>
        """,
        unsafe_allow_html=True
    )

if __name__ == "__main__":
    main()
