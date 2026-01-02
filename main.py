from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions
from selenium.webdriver.support.wait import WebDriverWait
from selenium.common import TimeoutException
from fake_useragent import UserAgent
from bs4 import BeautifulSoup
from time import sleep
from pprint import pprint
from unicodedata import normalize
from urllib.parse import urlparse
import logging
import string

logging.basicConfig(level=logging.ERROR, format='%(message)s')
logger = logging.getLogger(__name__)

# KEYWORDS = ['дизайн', 'фото', 'web', 'python']
KEYWORDS = ['File', 'Guide', 'song', 'neural networks', 'python']

ua = UserAgent()




def setup_driver():
    options = webdriver.FirefoxOptions()
    options.add_argument('--headless')
    options.add_argument(f'user-agent={ua.random}')
    driver = webdriver.Firefox(options=options)
    return driver

def scrape_content(driver, url):
    driver.get(url)
    sleep(5)
    html = driver.page_source

    soup = BeautifulSoup(html, "html5lib")
    parsed_data = []

    table = str.maketrans("", "", string.punctuation)

    articles = soup.find_all('article')
    for article in articles:
        try:
            # Create the list of words
            body = article.find('div', class_='article-formatted-body').text.split()
            text = [normalize('NFKD', el).lower().strip() for el in body]
            title = article.find('a', class_='tm-title__link')
            if title is not None:
                split_title = title.span.text.split()
                text = [normalize('NFKD', el).lower().strip() for el in split_title + body]
            # Remove punctuation
            cleaned_text = [el.translate(table) for el in text]
            # Find articles with keywords
            if any(word.lower() in cleaned_text for word in KEYWORDS):
                date = article.find('time')
                if date is not None:
                    date = date['datetime']
                link = article.find('a', class_='tm-article-datetime-published_link')
                if link is not None:
                    parse_object = urlparse(url)
                    netloc = parse_object.netloc
                    link = 'https://' + netloc + link['href']
                parsed_data.append(f'<{date}> - <{title.span.text}> - <{link}>')
        except Exception as e:
            logger.error(f"Error during web scraping: {e}")
        finally:
            driver.quit()

    if parsed_data:
        return parsed_data
    return 'Nothing found'

if __name__ == '__main__':
    driver = setup_driver()
    extracted_inf = scrape_content(driver, 'https://habr.com/en/feed/')
    print(extracted_inf)

