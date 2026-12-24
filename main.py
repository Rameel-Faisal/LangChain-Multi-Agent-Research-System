from src.tools.tools import web_search, scrape_url


result = scrape_url.invoke({
    "url": "https://techcrunch.com/category/artificial-intelligence/"
})

print(result)