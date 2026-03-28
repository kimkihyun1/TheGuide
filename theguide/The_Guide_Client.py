# The_Guide_Client/ 0524 / 19:18
# TCP 통신으로 이미지를 서버에 전송
# 이미지 크기와 데이터 전송 -> 모드 전송 -> 결과값 받는 순서
# 종료버튼 클릭시 서버와 연결 종료

# theguide_client_1_0_3 / 0523 / 20:19
# TCP 통신으로 이미지를 서버에 전송
# 이미지 전송 후 모드 송신

import socket

class Client:
    def __init__(self, host, port):
        self.host = host
        self.port = port
        self.client_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)

    def connect(self):
        try:
            self.client_socket.connect((self.host, self.port))
            print(f"서버에 연결되었습니다: {self.host}:{self.port}")
        except Exception as e:
            print(f"서버에 연결할 수 없습니다: {e}")

    def send_image(self, image_path):
        try:
            with open(image_path, "rb") as f:
                image_data = f.read()

            # 이미지 크기 전송 (8바이트)
            image_size = len(image_data)
            self.client_socket.sendall(image_size.to_bytes(4, byteorder='big'))
            print(f"이미지 크기를 서버로 전송했습니다: {image_size} 바이트")

            # 이미지 데이터 전송
            self.client_socket.sendall(image_data)
            print("이미지를 서버로 전송했습니다.")

            # 서버로부터 ACK 수신
            ack = self.client_socket.recv(3)
            if ack != b"ACK":
                print("서버에서 ACK를 수신하지 못했습니다.")
                return False

            return True

        except Exception as e:
            print(f"이미지를 서버로 전송하는 도중 오류가 발생했습니다: {e}")
            return False

    def send_mode(self, mode):
        try:
            # 모드 전송 (1바이트)
            self.client_socket.sendall(mode.to_bytes(1, byteorder='big'))
            print(f"모드를 서버로 전송했습니다: {mode}")

            # 서버로부터 결과 수신
            result = self.client_socket.recv(4096).decode('utf-8')
            print(f"서버로부터 받은 결과: {result}")

        except Exception as e:
            print(f"모드를 서버로 전송하는 도중 오류가 발생했습니다: {e}")

    def close(self):
        self.client_socket.close()
        print("클라이언트 소켓을 닫았습니다.")

if __name__ == "__main__":
    host = 'itnc.theguide.kro.kr'  # 서버 호스트
    port = 4401  # 포트 번호

    client = Client(host, port)
    client.connect()

    # 이미지 파일 경로 설정
    image_path = "/home/eyesserver/TEST_IMAGE/barcode_test.jpg"
    if client.send_image(image_path):
        while True:
            # 모드를 키보드로 입력 받음
            mode = int(input("모드를 선택하세요 (1: 상품, 2: 상황, 3: 종료): "))

            client.send_mode(mode)

            if mode in [1, 2]:
                # 결과값을 받은 후 통신을 종료
                break

    client.close()
    