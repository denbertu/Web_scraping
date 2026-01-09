import requests
from fake_useragent import UserAgent
from bs4 import BeautifulSoup
from time import sleep
from unicodedata import normalize
from urllib.parse import urlparse
import logging
import string

logging.basicConfig(level=logging.ERROR, format='%(message)s')
logger = logging.getLogger(__name__)


def scrape_content(url, user_agent=None):
    with requests.Session() as s:
        if user_agent:
            headers = {
                'User-Agent': user_agent
            }
            resp = s.get(url, headers=headers)
            
        resp = s.get(url)
        soup = BeautifulSoup(resp.content, "lxml")
        parsed_data = []

        table = str.maketrans("", "", string.punctuation)

        articles = soup.find_all('article')
        for article in articles:
            try:
                # Creating the list of words
                body = article.find('div', class_='article-formatted-body').text.split()
                text = [normalize('NFKD', el).lower().strip() for el in body]
                title = article.find('a', class_='tm-title__link')
                if title is not None:
                    split_title = title.span.text.split()
                    text = [normalize('NFKD', el).lower().strip() for el in split_title + body]
                # Removing punctuation
                cleaned_text = [el.translate(table) for el in text]
                # Finding articles with keywords
                if any(word.lower() in cleaned_text for word in KEYWORDS):
                    date = article.find('time')
                    if date is not None:
                        date = date['datetime']
                    link = article.find('a', class_='tm-article-datetime-published_link')
                    if link is not None:
                        parse_object = urlparse(url)
                        netloc = parse_object.netloc
                        link = 'https://' + netloc + link['href']
                    parsed_data.append(f'{date} {title.span.text} {link}')
            except Exception as e:
                logger.error(f"Error during web scraping: {e}")
        if parsed_data:
            return parsed_data
        return 'Nothing found'

if __name__ == '__main__':
    KEYWORDS = ['дизайн', 'фото', 'web', 'python']

    ua = UserAgent()

    extracted_inf = scrape_content('https://habr.com/en/feed/', ua.firefox)
    print(extracted_inf)

