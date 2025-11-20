
from flask import Flask, request, send_file, render_template
import requests
from bs4 import BeautifulSoup
import pandas as pd
import time
import random
from io import BytesIO

app = Flask(__name__)

def fetch_yibian(fno_id):
    url = f"https://yibian.hopto.org/db/?fno={fno_id}"
    headers = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"}
    retries = 3
    for attempt in range(retries):
        try:
            response = requests.get(url, headers=headers, timeout=10)
            if response.status_code == 200:
                soup = BeautifulSoup(response.text, "html.parser")
                name = soup.find("h2").get_text(strip=True) if soup.find("h2") else f"FNO {fno_id}"
                data = {}
                for row in soup.select("table tr"):
                    cols = row.find_all("td")
                    if len(cols) == 2:
                        key = cols[0].get_text(strip=True)
                        value = cols[1].get_text(strip=True)
                        data[key] = value
                return {"名稱": name, "FNO ID": fno_id, **data, "來源網址": url}
            else:
                time.sleep(2)
        except Exception as e:
            print(f"Error fetching {fno_id}: {e}")
            time.sleep(2)
    return None

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/query', methods=['POST'])
def query():
    start_id = int(request.form.get('start_id'))
    end_id = int(request.form.get('end_id'))
    results = []
    for fno_id in range(start_id, end_id + 1):
        data = fetch_yibian(fno_id)
        if data:
            results.append(data)
        time.sleep(random.uniform(1, 3))
    df = pd.DataFrame(results)
    output = BytesIO()
    df.to_excel(output, index=False)
    output.seek(0)
    return send_file(output, as_attachment=True, download_name="fangji.xlsx", mimetype="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet")

if __name__ == '__main__':
    app.run(debug=True)
