from scrapy.downloadermiddlewares.retry import RetryMiddleware
import time

class CustomRetryMiddleware(RetryMiddleware):
    def process_response(self, request, response, spider):
        if response.status == 429:  # Rate limited
            time.sleep(5)
        return super().process_response(request, response, spider)
