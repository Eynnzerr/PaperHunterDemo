import requests

if __name__ == '__main__':
    DIFY_API_KEY = "dataset-0Ql1wmhLX3ZGAZmBagPOoqSB"
    DIFY_BASE_URL = "http://localhost/v1"
    DATASET_ID = "9a1273f8-54ef-49b7-a337-e29df7edc316"  # UUID
    PDF_PATH = "./pdf/2512.20609v1.pdf"

    url = f"{DIFY_BASE_URL}/datasets/{DATASET_ID}/document/create_by_file"
    headers = {"Authorization": f"Bearer {DIFY_API_KEY}"}

    files = {
        'file': open(PDF_PATH, 'rb')
    }
    data = {
        'indexing_technique': 'high_quality',
        'process_rule': '{"mode": "automatic"}',
    }

    response = requests.post(url, headers=headers, files=files, data=data)
    print(response.json())
