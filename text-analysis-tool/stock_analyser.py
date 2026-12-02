try:
	import yfinance as yf  # type: ignore[import-not-found]
except ImportError as exc:
	raise ImportError(
		"yfinance is required. Install it with: pip install yfinance"
	) from exc
from datetime import datetime
import requests #type:ignore
from bs4 import BeautifulSoup #type:ignore
import os
from datetime import datetime
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
FILES_DIR = os.path.join(BASE_DIR, "files")#type:ignore
from analyze import analyze_file
 
def basicInfoToExtract(data):
    key_to_extract = ['sectorkey', 'sectorDisp', 'longBusinessSummary', 'website',"totalRevenue"
    "marketCap",
    "fullTimeEmployees",
    "currency" 
    ]
    basicInfo = {}
    for key in key_to_extract:
        if key in data:
            basicInfo[key] = data[key]
        else:
            basicInfo[key] = ''
    return basicInfo
def priceHistory(company):
    historyDf = company.history(period='12mo')
    price = historyDf['Open'].tolist()
    dates = historyDf.index.strftime('%Y-%m-%d').tolist()
    return [
        dates,
        price
    ]

def dataEarning(company):
    earningDf = company.earnings_dates
    allDates = earningDf.index.strftime('%Y-%m-%d').tolist()
    str_date = [datetime.strptime(date, '%Y-%m-%d') for date in allDates]
    current_date = datetime.now()
    future_date = [date.strftime('%Y-%m-%d') for date in str_date if date > current_date]
    #print(future_date)
    return future_date

headers ={
    'user-agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/153.0.0.0 Safari/537.36 Edg/153.0.0.0'
}
def htmlContentFromSoup(soup):
    allTextArticle = ''
    result = soup.find_all('div',{'class': 'caas-body'})
    for res in result:
        allTextArticle += res.text
    return allTextArticle
def getCompany_html_new(data):
    
    #print(data)#Remove Later
    mainTextArticle = ""
    for data_link in data:
        url = data_link['link']
        request = requests.get(url, headers=headers)
        soup = BeautifulSoup(request.text, 'html.parser')
        print(soup.prettify)
        if not soup.findAll(string='Continue reading'):
            mainTextArticle += htmlContentFromSoup(soup)            
    return mainTextArticle

def getCompanyNews(company):
    new_list = company.news
   # print(new_list) #Remove Later
    all_new_articles = []
    for news_dict in new_list:
        news_dict_file = {
            'link': news_dict['content']['clickThroughUrl']['url'],
            'title':news_dict['content']['title']
        }
        all_new_articles.append(news_dict_file)
    #print(new_list)
    return all_new_articles


def saveNewsToFile(ticker, news):
    if not news:
        return None
    os.makedirs(FILES_DIR, exist_ok=True)
    stamp = datetime.now().strftime("%Y-%m-%d")
    path = os.path.join(FILES_DIR, f"{ticker}_{stamp}_news.txt")
    with open(path, "w", encoding="utf-8") as f:
        for n in news:
            title = n.get("title", "").rstrip(".!? ")
            summary = n.get("summary", "")
            f.write(f"{title}. {summary}\n")
    return path


def getCompanyStockInfo(ticker):
    company = yf.Ticker(ticker)
    info = basicInfoToExtract(company.info)
    prices = priceHistory(company)
    earnings = dataEarning(company)

    try:
        news = getCompanyNews(ticker)
    except Exception:
        news = []

    news_file = saveNewsToFile(ticker, news)
    analysis = analyze_file(news_file) if news_file else None
    return {
        "info": info,
        "prices": prices,
        "earnings": earnings,
        "news_count": len(news),
        "news_file": saveNewsToFile(ticker, news),
    }
#getCompanyStockInfo("MSFT") 