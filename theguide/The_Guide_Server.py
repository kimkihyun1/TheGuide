import socket
from concurrent.futures import ThreadPoolExecutor
import logging
import multiprocessing
from PIL import Image
import io
import asyncio
import gpt_api          # 상황모드를 확인하기위한 API 호출
import barcode_api      # 바코드를 인식하여 상품명 호출을 위한 API 호출

class Server:
    def __init__(self, host, port, max_workers=None, max_image_size=15*1024*1024, timeout=180):
        self.host = host
        self.port = port
        self.max_image_size = max_image_size
        self.timeout = timeout
        self.server_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        self.server_socket.bind((self.host, self.port))
        self.server_socket.listen(5)
        self.is_running = True

        if max_workers is None:
            max_workers = multiprocessing.cpu_count() * 2
        self.executor = ThreadPoolExecutor(max_workers=max_workers)

        logging.basicConfig(filename='server.log', level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')

    async def handle_client(self, client_socket, client_address):
        print("클라이언트가 연결되었습니다.: ", client_address)
        logging.info("클라이언트 %s가 연결되었습니다.", client_address)
        client_socket.settimeout(self.timeout) 

        try:
            data = self.recv_all(client_socket, 4)  
            if not data:
                logging.error("클라이언트 %s의 이미지 크기를 받을 수 없음.", client_address)
                return

            image_size = int.from_bytes(data, byteorder='big')
            logging.info("클라이언트 %s의 수신할 이미지 크기: %s 바이트", client_address, image_size)

            if image_size > self.max_image_size:
                logging.error("클라이언트 %s의 이미지 크기 초과: %s 바이트 (최대 %s 바이트)", client_address, image_size, self.max_image_size)
                client_socket.sendall("이미지 크기가 15MB를 초과하여 받을 수 없습니다.".encode('utf-8'))
                return

            image_bytes = self.recv_all(client_socket, image_size)
            if not image_bytes:
                logging.error("클라이언트 %s의 데이터를 받을 수 없음.", client_address)
                return

            try:
                image = Image.open(io.BytesIO(image_bytes))
                image.verify()
                logging.info("클라이언트 %s의 이미지 검증 성공.", client_address)
            except Exception as e:
                logging.error("클라이언트 %s의 유효하지 않은 이미지 데이터입니다.", client_address)
                return

            img_path = '/home/eyesserver/Theguide_Server/Receive_Image.jpg'
            with open(img_path, "wb") as f:
                f.write(image_bytes)
            logging.info("클라이언트 %s의 이미지 저장이 완료되었습니다.", client_address)

            client_socket.sendall(b"ACK")

            mode_data = self.recv_all(client_socket, 1)  
            if not mode_data:
                return

            mode = mode_data[0]
            logging.info("수신한 모드 (1: 상품, 2: 상황, 3: 종료): %s", mode)

            if mode == 3:
                print("클라이언트가 연결을 종료했습니다.: ", client_address)
                logging.info("클라이언트 %s가 연결을 종료했습니다. ", client_address)
                return

            result = await self.process_image_async(img_path, mode)
            logging.info("클라이언트 %s의 결과 : %s", client_address, result)
            client_socket.sendall(result.encode('utf-8'))

        except socket.timeout:
            print(f"클라이언트 {client_address} 의 응답이 3분을 초과하여 연결을 해제 했습니다.")
            logging.error("클라이언트 %s의 응답이 3분을 초과하여 연결을 해제 했습니다.", client_address)
        except Exception as e:
            logging.error("클라이언트 %s의 에러 코드: %s", client_address, e)

        finally:
            client_socket.close()
            print("클라이언트 소켓이 닫혔습니다.: ", client_address)
            logging.info("클라이언트 소켓이 닫혔습니다.: %s", client_address)

    def recv_all(self, client_socket, num_bytes):
        data = bytearray()
        while len(data) < num_bytes:
            packet = client_socket.recv(num_bytes - len(data))
            if not packet:
                return None
            data.extend(packet)
        return data

    async def process_image_async(self, img_path, mode):
        if mode == 1:
            result = await asyncio.to_thread(barcode_api.barcode_model, img_path)
        elif mode == 2:
            result = await asyncio.to_thread(gpt_api.gpt_model, img_path)
        else:
            result = "알 수 없는 모드입니다."
        return result

    def run(self):
        print("서버 대기중...\n\n")
        logging.info("서버 대기중...")
        while self.is_running:
            client_socket, client_address = self.server_socket.accept()
            self.executor.submit(asyncio.run, self.handle_client(client_socket, client_address))

    def stop_server(self):
        self.is_running = False
        self.server_socket.close()
        self.executor.shutdown(wait=True)
        print("서버가 종료 되었습니다. \n\n")
        logging.info("서버가 종료 되었습니다.")

if __name__ == "__main__":
    import os
    host = os.getenv('SERVER_HOST', '192.168.1.2')  
    port = int(os.getenv('SERVER_PORT', 4400))      
    server = Server(host, port)
    try:
        server.run()
    except KeyboardInterrupt:
        server.stop_server()
        print("서버가 종료 되었습니다.\n\n")
        logging.info("서버가 종료 되었습니다.")
