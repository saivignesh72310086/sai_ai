import requests
from config import GEMINI_API_KEY

def list_models():
    url = 'https://generativelanguage.googleapis.com/v1beta/models'
    params = {'key': GEMINI_API_KEY}
    try:
        response = requests.get(url, params=params, timeout=10)
        print(f'Status: {response.status_code}')
        if response.status_code == 200:
            data = response.json()
            print('Available models:')
            for model in data.get('models', []):
                name = model.get('name', '')
                if 'gemini' in name.lower():
                    print(f"  - {name}")
        else:
            print(f'Error: {response.text}')
    except Exception as e:
        print(f'Exception: {e}')

def test_gemini():
    # Try with gemini-2.0-flash
    url = 'https://generativelanguage.googleapis.com/v1beta/models/gemini-2.0-flash:generateContent'
    headers = {'Content-Type': 'application/json'}
    params = {'key': GEMINI_API_KEY}
    payload = {
        'contents': [{
            'parts': [{
                'text': 'Hello, can you respond with just: API test successful'
            }]
        }],
        'generationConfig': {
            'temperature': 0.7,
            'maxOutputTokens': 50,
        }
    }
    try:
        response = requests.post(url, headers=headers, params=params, json=payload, timeout=10)
        print(f'Status: {response.status_code}')
        if response.status_code == 200:
            data = response.json()
            result = data['candidates'][0]['content']['parts'][0]['text'].strip()
            print(f'Response: {result}')
            print('✅ Gemini API working!')
        else:
            print(f'Error: {response.text}')
    except Exception as e:
        print(f'Exception: {e}')

if __name__ == "__main__":
    print("Listing available models...")
    list_models()
    print("\nTesting with gemini-1.0-pro...")
    test_gemini()