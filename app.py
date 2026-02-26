from flask import Flask, render_template, request
import requests
from bs4 import BeautifulSoup

app = Flask(__name__)

def get_fund_price(fund_code):
    url = f"https://www.tefas.gov.tr/FonAnaliz.aspx?FonKod={fund_code.upper()}"
    headers = {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
    }
    
    try:
        response = requests.get(url, headers=headers)
        soup = BeautifulSoup(response.content, 'html.parser')
        
        # TEFAS sayfasındaki fiyat bilgisini çeken kısım
        # Sayfa yapısı değişirse bu class adının güncellenmesi gerekebilir
        price_element = soup.find('span', {'class': 'top-list-bg-color'}) 
        
        if price_element:
            price_str = price_element.text.replace(',', '.')
            return float(price_str)
        return None
    except Exception as e:
        print(f"Hata: {e}")
        return None

@app.route('/', methods=['GET', 'POST'])
def index():
    result = None
    if request.method == 'POST':
        fund_code = request.form.get('fund_code')
        quantity = float(request.form.get('quantity'))
        
        price = get_fund_price(fund_code)
        
        if price:
            total_value = price * quantity
            result = {
                'code': fund_code.upper(),
                'price': price,
                'quantity': quantity,
                'total': round(total_value, 2)
            }
        else:
            result = {'error': 'Fon bulunamadı veya fiyat çekilemedi.'}
            
    return render_template('index.html', result=result)

if __name__ == '__main__':
    app.run(debug=True)