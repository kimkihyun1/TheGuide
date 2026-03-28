from pyzbar.pyzbar import decode
from PIL import Image
import xml.etree.ElementTree as ET
import yolo

def extract_barcode(image_path):
    """
    이미지를 열고 바코드를 디코딩합니다
    """
    image = Image.open(image_path)
    decoded_objects = decode(image)
    for obj in decoded_objects:
        if obj.type in ["EAN13", "CODE128"]:  # 지원하는 바코드 유형을 확인합니다
            return obj.data.decode("utf-8")
    return None

def find_product_name_by_barcode(xml_file_path, barcode):
    """
    XML 파일을 파싱하여 주어진 바코드에 해당하는 상품명을 찾습니다.
    """
    tree = ET.parse(xml_file_path)
    root = tree.getroot()

    # 모든 <BAR_CD> 요소와 <PRDLST_NM> 요소를 순서대로 찾습니다
    elements = list(root)
    for i in range(len(elements) - 1):
        if elements[i].tag == 'BAR_CD' and elements[i].text == barcode:
            if elements[i + 1].tag == 'PRDLST_NM':
                return elements[i + 1].text

    return None

def barcode_model(img_path):
    """
    이미지를 받아 바코드를 추출하고, 해당 바코드로 XML 파일에서 상품명을 찾습니다.
    """
    xml_file_path = "/home/eyesserver/Theguide_Server/simplified_product_info_sorted.xml"  # XML 파일 경로

    # 이미지에서 바코드를 추출합니다
    barcode = extract_barcode(img_path)
    if barcode:
        # XML 파일에서 바코드로 상품명을 찾습니다
        product_name = find_product_name_by_barcode(xml_file_path, barcode)
        if product_name:
            print("바코드를 확인했고 정보를 찾았습니다.")
            return product_name
        else:
            print("바코드를 인식했지만 정보를 찾을 수 없습니다.")
            return yolo.yolo_model(img_path)
    else:
        print("바코드를 인식하지 못했습니다.")
        return yolo.yolo_model(img_path)
