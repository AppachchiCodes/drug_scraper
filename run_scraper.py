#!/usr/bin/env python3
"""
Main script to run the drugs scraper for WebMD
"""
import os
import subprocess
import sys

def setup_project():
    """Create the project directory structure"""
    directories = [
        'drugs_scraper',
        'drugs_scraper/spiders',
        'output'
    ]
    
    for directory in directories:
        os.makedirs(directory, exist_ok=True)
        
    # Create __init__.py files
    init_files = [
        'drugs_scraper/__init__.py',
        'drugs_scraper/spiders/__init__.py'
    ]
    
    for init_file in init_files:
        if not os.path.exists(init_file):
            with open(init_file, 'w') as f:
                f.write('')

def run_spider():
    """Run the spider"""
    print("Starting WebMD drugs scraper...")
    print("Make sure you have installed the requirements: pip install -r requirements.txt")
    
    # Setup project structure
    setup_project()
    
    try:
        # Run the spider
        result = subprocess.run([
            'scrapy', 'crawl', 'drugs',
            '-s', 'FEED_FORMAT=csv',
            '-s', 'FEED_URI=output/scraped_drugs.csv'
        ], cwd='.', capture_output=True, text=True)
        
        if result.returncode == 0:
            print("Scraping completed successfully!")
            print("Results saved in output/ directory")
        else:
            print(f"Error running scraper: {result.stderr}")
            
    except FileNotFoundError:
        print("Error: Scrapy not found. Please install it using: pip install scrapy")
        
if __name__ == "__main__":
    run_spider()
