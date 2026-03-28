import os
from openai import OpenAI
import base64


# OpenAI API 키 설정
os.environ["OPENAI_API_KEY"] = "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"
client = OpenAI()

def encode_image(image_path):
    with open(image_path, "rb") as image_file:
        return base64.b64encode(image_file.read()).decode("utf-8")


def gpt_model(img_path):
    
    base64_image = encode_image(img_path)

    response = client.chat.completions.create(
        model="gpt-4o",
        messages=[
            {"role": "system", "content": "너는 편의점 에서 상황을 분석하여 나에게 왼쪽이나 오른쪽에 무슨 상품들이 있는 코너인지 말해줘"},
            {"role": "user", "content": [
                {"type": "text", "text": "편의점이나 마트 사진인데 왼쪽,오른쪽에 무슨 상품 코너인지만 말해줘!"},
                {"type": "image_url", "image_url": {
                    "url": f"data:image/png;base64,{base64_image}"}
                }  
            ]}
        ],
        temperature=0.0,
    )

    return(response.choices[0].message.content)


