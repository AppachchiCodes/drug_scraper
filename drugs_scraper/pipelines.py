import json
import csv
import os

class DrugsPipeline:
    def __init__(self):
        self.items = []
        
    def open_spider(self, spider):
        # Create output directory if it doesn't exist
        os.makedirs('output', exist_ok=True)
        
    def process_item(self, item, spider):
        self.items.append(dict(item))
        return item
    
    def close_spider(self, spider):
        # Save to JSON
        with open('output/drugs_data.json', 'w', encoding='utf-8') as f:
            json.dump(self.items, f, indent=2, ensure_ascii=False)
            
        # Save to CSV
        if self.items:
            with open('output/drugs_data.csv', 'w', newline='', encoding='utf-8') as f:
                writer = csv.DictWriter(f, fieldnames=self.items[0].keys())
                writer.writeheader()
                writer.writerows(self.items)
                
        spider.logger.info(f'Saved {len(self.items)} items to output/drugs_data.json and output/drugs_data.csv')
