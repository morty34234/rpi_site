import requests
import uuid
import time
from django.conf import settings


class DirectGigaChat:
    def __init__(self):
        self.api_key = settings.GIGACHAT_CREDENTIALS
        self.access_token = None
        self.token_expiry = 0

    def _get_token(self):
        url = "https://ngw.devices.sberbank.ru:9443/api/v2/oauth"

        headers = {
            'Content-Type': 'application/x-www-form-urlencoded',
            'Accept': 'application/json',
            'RqUID': str(uuid.uuid4()),
            'Authorization': f'Bearer {self.api_key}',
        }

        data = {
            'scope': 'GIGACHAT_API_PERS'
        }

        try:
            print(f"🔄 Получение токена через API v2...")
            response = requests.post(url, headers=headers, data=data, verify=False, timeout=30)

            print(f"Статус ответа: {response.status_code}")

            if response.status_code == 200:
                token_data = response.json()
                self.access_token = token_data.get('access_token')
                self.token_expiry = time.time() + 1500
                print(f"✅ Токен успешно получен!")
                return self.access_token
            else:
                print(f"❌ Ошибка получения токена: {response.status_code}")
                print(f"Ответ: {response.text}")
                return None

        except Exception as e:
            print(f"❌ Исключение: {e}")
            return None

    def _ensure_token(self):
        if not self.access_token or time.time() >= self.token_expiry:
            return self._get_token()
        return self.access_token

    def get_response(self, message):
        try:
            token = self._ensure_token()
            if not token:
                return "Не удалось получить токен доступа."

            url = "https://gigachat.devices.sberbank.ru/api/v1/chat/completions"

            headers = {
                'Authorization': f'Bearer {token}',
                'Content-Type': 'application/json'
            }

            payload = {
                "model": "GigaChat-2",
                "messages": [
                    {
                        "role": "user",
                        "content": message
                    }
                ],
                "temperature": 0.7,
                "max_tokens": 500
            }

            print(f"🔄 Отправка запроса к GigaChat API...")
            response = requests.post(url, headers=headers, json=payload, verify=False, timeout=60)

            print(f"Статус ответа API: {response.status_code}")

            if response.status_code == 200:
                result = response.json()
                if 'choices' in result and len(result['choices']) > 0:
                    answer = result['choices'][0]['message']['content']
                    print(f"✅ Ответ получен")
                    return answer
                else:
                    return f"Неожиданный формат ответа: {result}"

            elif response.status_code == 401:
                print("Токен истек, обновляем...")
                self.access_token = None
                return self.get_response(message)

            elif response.status_code == 402:
                return "Лимит токенов исчерпан. Создайте новый проект в Sber Studio."

            elif response.status_code == 404:
                return "Модель не найдена. Попробуйте использовать 'GigaChat' вместо 'GigaChat-2'"

            else:
                return f"Ошибка API: {response.status_code}"

        except Exception as e:
            print(f"❌ Ошибка: {e}")
            return f"Ошибка: {str(e)}"