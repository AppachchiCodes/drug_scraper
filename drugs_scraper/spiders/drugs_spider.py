import scrapy
from drugs_scraper.items import DrugItem
import re
from urllib.parse import urljoin

class DrugsSpider(scrapy.Spider):
    name = 'drugs'
    allowed_domains = ['webmd.com']
    
    # specific list of generic drug names
    drug_names = [
        'amiodarone',
        'aspirin',
        'balanced salt solution',
        'bupivacaine',
        'cardioplegia',
        'calcium polystyrene sulphonate',
        'desferrioxamine',
        'dexamethasone',
        'diazepam',
        'digoxin',
        'dobutamine',
        'factor vii',
        'factor ix',
        'enoxaparin',
        'ergometrine',
        'etomidate',
        'factor viii',
        'fentanyl',
        'furosemide',
        'glyceryl trinitrate',
        'heparin',
        'immunoglobulin',
        'isoprenaline',
        'ketamine',
        'labetalol',
        'mannitol',
        'mesna',
        'methylene blue',
        'morphine',
        'noradrenaline',
        'oxytocin',
        'phenobarbital',
        'potassium chloride',
        'protamine',
        'sevoflurane',
        'sildenafil',
        'tranexamic acid'
    ]
    
    def start_requests(self):
        for drug_name in self.drug_names:
            # WebMD search URL for each drug
            search_url = f'https://www.webmd.com/drugs/2/search?type=drugs&query={drug_name}'
            yield scrapy.Request(
                url=search_url,
                callback=self.parse_search_results,
                meta={'drug_name': drug_name},
                dont_filter=True
            )
    
    def parse_search_results(self, response):
        drug_name = response.meta['drug_name']
        
        # Check if search results page exists
        if response.status == 404:
            self.logger.warning(f'Search results not found for: {drug_name}')
            return
        
        # Find the first drug result link
        drug_links = response.css('a[href*="/drugs/2/drug"]::attr(href)').getall()
        
        if not drug_links:
            # Try alternative selectors for WebMD drug links
            drug_links = response.css('.search-results a[href*="drug"]::attr(href)').getall()
        
        if drug_links:
            # Use the first result
            drug_url = urljoin(response.url, drug_links[0])
            yield scrapy.Request(
                url=drug_url,
                callback=self.parse_drug_page,
                meta={'drug_name': drug_name},
                dont_filter=True
            )
        else:
            self.logger.warning(f'No drug links found for: {drug_name}')
            # Create empty item
            item = DrugItem()
            item['generic_name'] = drug_name
            for field in ['brand_name', 'category', 'indications', 'dosage', 'side_effects', 'contraindications', 'interactions']:
                item[field] = 'N/A'
            yield item
    
    def parse_drug_page(self, response):
        drug_name = response.meta['drug_name']
        
        # Check if page exists
        if response.status == 404:
            self.logger.warning(f'Drug page not found for: {drug_name}')
            return
            
        item = DrugItem()
        
        # Extract generic name from WebMD
        generic_name = response.css('h1::text').get()
        if not generic_name:
            generic_name = response.css('.drug-title::text, .page-title::text').get()
        if not generic_name:
            generic_name = drug_name
        item['generic_name'] = generic_name.strip() if generic_name else drug_name
        
        # Extract brand names from WebMD
        brand_names = []
        
        # Look for brand names in various sections
        brand_sections = response.css('.brand-names, .brands, .drug-brand')
        for section in brand_sections:
            brands = section.css('::text').getall()
            brand_names.extend([brand.strip() for brand in brands if brand.strip() and len(brand.strip()) > 1])
        
        # Alternative: look in the main content for brand information
        if not brand_names:
            content_text = response.css('.drug-overview, .content-main').css('::text').getall()
            full_text = ' '.join([text.strip() for text in content_text if text.strip()])
            
            # Find brand names mentioned in text
            brand_patterns = [
                r'brand names?[:\s]+([^.]+)',
                r'also known as[:\s]+([^.]+)',
                r'marketed as[:\s]+([^.]+)'
            ]
            
            for pattern in brand_patterns:
                matches = re.findall(pattern, full_text, re.IGNORECASE)
                for match in matches:
                    brands = [b.strip() for b in match.split(',')]
                    brand_names.extend(brands)
            
        item['brand_name'] = ', '.join(list(set(brand_names))) if brand_names else 'N/A'
        
        # Extract drug category/class from WebMD
        category_text = ''
        
        # Look for drug class information
        class_sections = response.css('.drug-class, .classification, .category')
        if class_sections:
            category_text = ' '.join(class_sections.css('::text').getall())
        
        # Alternative category extraction from content
        if not category_text:
            content = response.css('.drug-overview, .content-main').css('::text').getall()
            full_content = ' '.join([text.strip() for text in content if text.strip()])

cat >> drugs_scraper/spiders/drugs_spider.py << 'EOF'
            
            # Look for drug class mentions
class_patterns = [
                r'drug class[:\s]+([^.]+)',
                r'belongs to[:\s]+([^.]+)',
                r'type of[:\s]+([^.]+)',
                r'category[:\s]+([^.]+)'
            ]
for pattern in class_patterns:
                matches = re.findall(pattern, full_content, re.IGNORECASE)
                if matches:
                    category_text = matches[0]
                    break
                item['category'] = self.clean_text(category_text) if category_text else 'N/A'
        
        # Extract indications/uses from WebMD
                indications = []
        
        # Look for uses sections
uses_sections = response.css('.uses, .indications, .what-is-it-used-for')
for section in uses_sections:
            section_text = section.css('::text').getall()
            full_text = ' '.join([text.strip() for text in section_text if text.strip()])
            indications.append(full_text)
        
        # Alternative: look in main content for usage information
if not indications:
            content = response.css('.drug-overview, .content-main').css('::text').getall()
            full_content = ' '.join([text.strip() for text in content if text.strip()])
            
            # Find sentences that mention uses/indications
            sentences = re.split(r'[.!?]', full_content)
            for sentence in sentences:
                if any(keyword in sentence.lower() for keyword in ['used to', 'used for', 'treats', 'treatment of', 'prescribed for']):
                    if len(sentence.strip()) > 10:  # Filter out very short sentences
                        indications.append(sentence.strip())
        
        item['indications'] = '. '.join(indications[:3]) if indications else 'N/A'
        
        # Extract other information from the same page
        self.extract_additional_info(response, item)
        
        yield item
    
    def extract_additional_info(self, response, item):
        """Extract dosage, side effects, interactions, and contraindications from the current page"""
        
        # Extract dosage information
        dosage_info = []
        dosage_sections = response.css('.dosage, .dose, .how-to-use')
        for section in dosage_sections:
            text = ' '.join(section.css('::text').getall()).strip()
            if text:
                dosage_info.append(text)
        
        # Look for dosage in content
        if not dosage_info:
            content = response.css('body').css('::text').getall()
            full_content = ' '.join([text.strip() for text in content if text.strip()])
            
            # Find dosage-related sentences
            sentences = re.split(r'[.!?]', full_content)
            for sentence in sentences:
                if any(keyword in sentence.lower() for keyword in ['mg', 'dose', 'dosage', 'daily', 'twice', 'once']):
                    if len(sentence.strip()) > 10:
                        dosage_info.append(sentence.strip())
        
        item['dosage'] = '. '.join(dosage_info[:3]) if dosage_info else 'N/A'
        
        # Extract side effects
        side_effects = []
        effects_sections = response.css('.side-effects, .adverse-effects, .warnings')
        for section in effects_sections:
            effects_list = section.css('li::text, p::text').getall()
            side_effects.extend([effect.strip() for effect in effects_list if effect.strip() and len(effect.strip()) > 3])
        
        item['side_effects'] = '. '.join(side_effects[:10]) if side_effects else 'N/A'
        
        # Extract interactions
        interactions = []
        interaction_sections = response.css('.interactions, .drug-interactions')
        for section in interaction_sections:
            interaction_list = section.css('li::text, p::text').getall()
            interactions.extend([interaction.strip() for interaction in interaction_list if interaction.strip() and len(interaction.strip()) > 3])
        
        item['interactions'] = '. '.join(interactions[:5]) if interactions else 'N/A'
        
        # Extract contraindications
        contraindications = []
        contra_sections = response.css('.contraindications, .warnings, .precautions')
        for section in contra_sections:
            contra_list = section.css('li::text, p::text').getall()
            contraindications.extend([contra.strip() for contra in contra_list if contra.strip() and len(contra.strip()) > 3])
        
        item['contraindications'] = '. '.join(contraindications[:5]) if contraindications else 'N/A'
    
def handle_error(self, failure):
        # Handle failed requests
        self.logger.error(f'Request failed: {failure.request.url}')
        item = failure.request.meta.get('item')
        drug_name = failure.request.meta.get('drug_name')
        
        if not item and drug_name:
            # Create a basic item if none exists
            item = DrugItem()
            item['generic_name'] = drug_name
            for field in ['brand_name', 'category', 'indications', 'dosage', 'side_effects', 'contraindications', 'interactions']:
                item[field] = 'N/A'
        
        if item:
            # Fill missing fields with N/A and yield the item
            for field in ['brand_name', 'category', 'indications', 'dosage', 'side_effects', 'contraindications', 'interactions']:
                if field not in item:
                    item[field] = 'N/A'
            yield item
    
def clean_text(self, text):
        """Clean and normalize text"""
        if not text:
            return 'N/A'
        # Remove extra whitespace and newlines
        text = ' '.join(text.split())
        # Remove common unwanted characters
        text = re.sub(r'[^\w\s\.,;:\-()]', '', text)
        return text.strip()
