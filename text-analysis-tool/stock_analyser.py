try:
	import yfinance as yf  # type: ignore[import-not-found]
except ImportError as exc:
	raise ImportError(
		"yfinance is required. Install it with: pip install yfinance"
	) from exc
from datetime import datetime
import requests #type:ignore
 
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
def getCompany_html_new(data):
    url = data[0]['link']
    request = requests.get(url, headers=headers)
    return request.text

def getCompanyNews(company):
    new_list = company.news
    all_new_articles = []
    for news_dict in new_list:
        news_dict_file = {
            'link': news_dict['content']['clickThroughUrl']['url'],
            'title':news_dict['content']['title']
        }
        all_new_articles.append(news_dict_file)
    #print(new_list)
    return all_new_articles

def getCompanyStockInfo(ticker):
    company = yf.Ticker(ticker)
    data = basicInfoToExtract(company.info)
    priceHistoryData = priceHistory(company)
    earnings = dataEarning(company)
    news = getCompanyNews(company)
    html_news = getCompany_html_new(news)
    print(html_news)
    #print(news)
    #print(data)
    #print(priceHistoryData)
    
getCompanyStockInfo("MSFT") 