import json
import base64
from datetime import datetime
import requests
# URLs de interesse:
# DI x Pré: {"language":"pt-br","id":"PRE","pageNumber":2,"pageSize":20,"date":"2026-02-19"}
# Ajuste Pré: {"language":"pt-br","id":"APR","pageNumber":1,"pageSize":20,"date":"2026-02-19"}

# DI x TR: {"language":"pt-br","id":"TR","pageNumber":1,"pageSize":20,"date":"2026-02-19"}
LANGUAGE='pt-br'
PAGE_SIZE=40
BASE_URL='https://sistemaswebb3-derivativos.b3.com.br/referenceRatesProxy/Search/GetList'
def encode_to_b64(data):
  bytes_to_encode = json.dumps(data).encode('utf-8')
  encoded_bytes = base64.b64encode(bytes_to_encode)
  encoded_string = encoded_bytes.decode('utf-8')

  return encoded_string

def assemble_b3_request(rate_api_id, page_number=1):
  today_iso_date = datetime.now().date().isoformat()
  opts = {
    'language':LANGUAGE,
    'id': rate_api_id,
    'pageNumber': page_number,
    'pageSize': 40,
    'date': today_iso_date
  }

  encoded = encode_to_b64(opts)
  return opts, encoded


def get_paginated_data(rate_api_id):
  # 'page': {'pageNumber': 1, 'pageSize': 40, 'totalRecords': 277, 'totalPages': 7}
  output_data = []
  total_pages = -1
  curr_page = 1
  opts, encoded = assemble_b3_request(rate_api_id=rate_api_id, page_number=curr_page)
  api_url = f'{BASE_URL}/{encoded}'
  response = requests.get(api_url)

  if response.status_code == 200:
    response_data = response.json()
    results = response_data['results']
    output_data.extend(response_data['results'])
    
    pagination =response_data['page']
    total_pages = pagination['totalPages']
    curr_page += 1
    while curr_page < total_pages:
      opts, encoded = assemble_b3_request(
        rate_api_id=rate_api_id,
        page_number=curr_page
      )

      api_url = f'{BASE_URL}/{encoded}'
      response = requests.get(api_url)

      response_data = response.json()
      results = response_data['results']
      output_data.extend(response_data['results'])
      
      pagination =response_data['page']
     
      curr_page += 1
    
  else:
    print('Some error')
  
  return output_data


def extract_and_parse(rate_api_id):
  data = get_paginated_data(rate_api_id)
  
  with open('data.json', 'w') as f:
    json.dump(data, f)
  
 
extract_and_parse(rate_api_id='TR')