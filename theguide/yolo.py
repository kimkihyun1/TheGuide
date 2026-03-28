import torch
import product_dict
import clova_ocr
from ultralytics import YOLO


#YOLO 모델 함수
def yolo_model(img_path):
    products_list = product_dict.products_list

    # 모델 로드
    # 폴더 : yolov8n/best.pt 파일이 있는 경로에 맞게 지정
    model = YOLO("/home/eyesserver/Theguide_Server/best.pt")
    results = model.predict(source=img_path)

    # model이 제품을 감지하지 못할 시 OCR을 통해 동작한다.
    empty_tensor = torch.empty(0).to("cuda")
    if torch.equal(results[0].boxes.cls, empty_tensor):
        return clova_ocr.clova_model(img_path)

    # 여러개 추출된 박스들 중에서 가장 큰 박스만 추출
    max_area = 0
    max_r = None

    for r in results:
        # cls의 리스트가 비어있으면 감지를 못한 것
        if r.boxes.cls.numel() == 0:
            continue
        xyxy_list = r.boxes.xyxy[0].tolist()
        x1, y1, x2, y2 = xyxy_list
        area = abs(x2 - x1) * abs(y2 - y1) # 음수가 될수도 있으므로 절대값 적용

        if area > max_area:
            max_area = area
            max_r = r

    product_names = [] # 추출된 제품명
    confidence_scores = [] # 추출된 예측률

    num = int(max_r.boxes.cls[0].item())
    procudct_name = max_r.names[num]
    product_conf = max_r.boxes.conf[0].item()
    product_names.append(products_list.get(procudct_name))
    confidence_scores.append(product_conf)

    # 예측률이 0.5 보다 크면 제품명 리턴, 그렇지 않으면 OCR로 작동
    if confidence_scores[0] > 0.5:
        return product_names[0]
    else:
        return clova_ocr.clova_model(img_path)