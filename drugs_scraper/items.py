import scrapy

class DrugItem(scrapy.Item):
    generic_name = scrapy.Field()
    brand_name = scrapy.Field()
    category = scrapy.Field()
    indications = scrapy.Field()
    dosage = scrapy.Field()
    side_effects = scrapy.Field()
    contraindications = scrapy.Field()
    interactions = scrapy.Field()
