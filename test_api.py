import requests, json

print("Testing Chat API with verbose error...")
try:
    response = requests.post(
        "http://127.0.0.1:8000/api/chat/query",
        json={"question": "What is the term?"},
        timeout=120
    )
    print("Status Code:", response.status_code)
    print("Raw text:", response.text[:2000])
    if response.headers.get("content-type", "").startswith("application/json"):
        print("Response JSON:", response.json())
except Exception as e:
    print("Exception:", e)
