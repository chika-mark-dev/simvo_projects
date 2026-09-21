try:
	import yfinance as yf  # type: ignore[import-not-found]
except ImportError as exc:
	raise ImportError(
		"yfinance is required. Install it with: pip install yfinance"
	) from exc
 
 
def basicInfoToExtract(data):
    key_to_extract = ['sectorkey', 'sectorDisp', 'longBusinessSummary', 'website',"totalRevenue"
    "marketCap",
    "fullTimeEmployees",
    "marketCap",
    "currency" 
    ]
    basicInfo = {}
    for key in key_to_extract:
        if key in data:
            basicInfo[key] = data[key]
        else:
            basicInfo[key] = ''
    return basicInfo
def getCompanyStockInfo(ticker):
    company = yf.Ticker(ticker)
    data = basicInfoToExtract(company.info)
    print(data)
    
getCompanyStockInfo("MSFT") 