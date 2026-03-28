import requests
import uuid
import time
import json

# 박스 넓이 계산 함수
def calculate_area(rectangle):
    x1, y1 = rectangle[0]['x'], rectangle[0]['y'] # 아래 왼쪽 좌표
    x2, y2 = rectangle[1]['x'], rectangle[1]['y']  # 아래 오른쪽 좌표
    x3, y3 = rectangle[2]['x'], rectangle[2]['y']  # 위 오른쪽 좌표표
    x4, y4 = rectangle[3]['x'], rectangle[3]['y']  # 위 왼쪽 좌표

    width = max(x2 - x1, x3 - x4)
    height = max(y4 - y1, y3 - y2)

    area = width * height # 넓이 계산

    return area

def clova_model(img):
    api_url = 'https://o0x8zvxtmt.apigw.ntruss.com/custom/v1/30905/5cd7d146c484c84b8defe025659cd94cd9fd4a29bf450e062eab7886b1a99f96/general'
    secret_key = 'b2N2a1l6THhCUGhBWWtoRUlwQkpEQmNQTXl3WUF2ckk='
    image_file = img

    request_json = {
        'images': [
            {
                'format': 'jpg',
                'name': 'demo'
            }
        ],
        'requestId': str(uuid.uuid4()),
        'version': 'V2',
        'timestamp': int(round(time.time() * 1000))
    }

    payload = {'message': json.dumps(request_json).encode('UTF-8')}
    files = [
      ('file', open(image_file,'rb'))
    ]
    headers = {
      'X-OCR-SECRET': secret_key
    }

    response = requests.request("POST", api_url, headers=headers, data = payload, files = files)
    #print(response)
    #print(response.json())
    bbox_text_list = []
    
    if len(response.json()['images'][0]['fields']) == 0:
        return '글자를 인식할 수 없습니다. 상품을 돌려서 다시 사진을 찍어주세요.'
        
    # 원래 코드는 print(response.text.encode('utf8'))이지만 수정
    for i in response.json()['images'][0]['fields']:
        box = i['boundingPoly']['vertices']
        text = i['inferText']
        bbox_text_list.append([box, text])

    max_area = 0
    max_text = None

    for bbox, text in bbox_text_list:
        area = calculate_area(bbox)

        if area > max_area:
            max_area = area
            max_text = text

    #print(max_area, max_text)
    return max_text
    #print(response.text.encode('utf8'))

