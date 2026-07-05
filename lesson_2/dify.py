import os
from dotenv import load_dotenv
import requests

load_dotenv()
BASE_URL = os.getenv('BASE_URL')
API_KEY = os.getenv('API_KEY')
headers = {
    "Authorization": f"Bearer {API_KEY}",
    "Content-Type": "application/json"
}
def send_message(question: str, user_id: int, conversation_id: str = ''):
    data = {
        "inputs": {},
        "query": question,
        "conversation_id": conversation_id,
        "user": user_id
    }
    try:
        response = requests.post(f'{BASE_URL}/chat-messages',headers=headers,json=data)
        if response.status_code == 200:
            result = response.json()
            return {
                'success': True,
                'text': result['answer'],
                'conversation_id': result.get('conversation_id')
            }
        elif response.status_code == 401:
            return {
                'success': False,
                'text': 'Неверный API_KEY'
            }
        elif response.status_code == 404:
            return {
                'success': False,
                'text': 'Неверный URL'
            }
        elif response.status_code == 500:
            return {
                'success': False,
                'text': 'Ошибка сервера'
            }
        else:
            print(f'Ошибка {response.status_code}')
            print(response.text)
    except requests.exceptions.ConnectionError:
        print('Нет подключения к интернету')
    except Exception as e:
        print(e)