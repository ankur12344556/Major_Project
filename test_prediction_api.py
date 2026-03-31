import requests
from bs4 import BeautifulSoup
import traceback

url = "http://127.0.0.1:8001/checkdisease"

try:
    print(f"Testing GET {url}")
    session = requests.Session()
    response = session.get(url)
    
    # Extract CSRF token
    csrf_token = None
    if 'csrftoken' in session.cookies:
        csrf_token = session.cookies['csrftoken']
    else:
        soup = BeautifulSoup(response.content, 'html.parser')
        csrf_input = soup.find('input', {'name': 'csrfmiddlewaretoken'})
        if csrf_input:
            csrf_token = csrf_input['value']

    print(f"CSRF Token: {csrf_token}")
    
    print(f"Testing POST {url}")
    headers = {}
    if csrf_token:
        headers['X-CSRFToken'] = csrf_token
        headers['Referer'] = url
        
    post_data = {
        'noofsym': '2',
        'symptoms[]': ['itching', 'skin_rash'],
        'csrfmiddlewaretoken': csrf_token
    }
    
    res = session.post(url, data=post_data, headers=headers)
    
    print("STATUS CODE:", res.status_code)
    try:
        print("JSON RESPONSE:", res.json())
    except:
        print("Response is not JSON.")
        soup = BeautifulSoup(res.content, 'html.parser')
        traceback_area = soup.find('textarea', {'id': 'traceback_area'})
        if traceback_area:
            print("DJANGO TRACEBACK:")
            print(traceback_area.text)
        else:
            exception_value = soup.find('pre', {'class': 'exception_value'})
            if exception_value:
                print("DJANGO EXCEPTION:", exception_value.text)
            else:
                print("TEXT START:", res.text[:500])

except Exception as e:
    traceback.print_exc()
