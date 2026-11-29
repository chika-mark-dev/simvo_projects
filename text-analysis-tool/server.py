from flask import Flask, abort, jsonify #type:ignore
app = Flask(__name__)

from stock_analyser import getCompanyStockInfo

@app.get('/health')
def health_check():
    return {'message': 'Flask is working'}

@app.get('/stock/<ticker>')
def stock_analyzer(ticker):
    ticker = ticker.upper()
    if len(ticker) > 5 or not ticker.isidentifier():
        abort(400, 'Invalid ticker')
    analysis = getCompanyStockInfo(ticker)
    if analysis:
        return analysis
    else:
        return {'data': 'Analysis for ' + ticker + ' Coming soon'}



if __name__== "__main__":
    app.run(debug=True)