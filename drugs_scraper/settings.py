BOT_NAME = 'drugs_scraper'

SPIDER_MODULES = ['drugs_scraper.spiders']
NEWSPIDER_MODULE = 'drugs_scraper.spiders'

# Obey robots.txt rules
ROBOTSTXT_OBEY = True

# Configure delays for requests
DOWNLOAD_DELAY = 3
RANDOMIZE_DOWNLOAD_DELAY = True

# Configure pipelines
ITEM_PIPELINES = {
    'drugs_scraper.pipelines.DrugsPipeline': 300,
}

# User agent
USER_AGENT = 'drugs_scraper (+http://www.yourdomain.com)'

# Configure AutoThrottle for respectful scraping
AUTOTHROTTLE_ENABLED = True
AUTOTHROTTLE_START_DELAY = 2
AUTOTHROTTLE_MAX_DELAY = 15
AUTOTHROTTLE_TARGET_CONCURRENCY = 1.0

# Enable logging
LOG_LEVEL = 'INFO'
