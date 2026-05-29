import socket
import struct
import numpy as np
import cv2
import time

HOST = "127.0.0.1"
PORT = 5000

REQUEST_FRAME = bytes([1])
END_FRAME = bytes([0])

def recv_exact(sock, size):
    data = b''

    while len(data) < size:
        packet = sock.recv(size - len(data))

        if not packet:
            return None

        data += packet

    return data

sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
sock.connect((HOST, PORT))

print("Connected to Unity.")

while True:

    # request frame
    sock.sendall(REQUEST_FRAME)

    # ACK
    ack = struct.unpack('i', recv_exact(sock, 4))[0]

    if ack != 1:
        print("Bad ACK")
        break

    posX = struct.unpack('f', recv_exact(sock, 4))[0]
    posY = struct.unpack('f', recv_exact(sock, 4))[0]
    posZ = struct.unpack('f', recv_exact(sock, 4))[0]
    rotW = struct.unpack('f', recv_exact(sock, 4))[0]
    rotX = struct.unpack('f', recv_exact(sock, 4))[0]
    rotY = struct.unpack('f', recv_exact(sock, 4))[0]
    rotZ = struct.unpack('f', recv_exact(sock, 4))[0]

    width = struct.unpack('i', recv_exact(sock, 4))[0]
    height = struct.unpack('i', recv_exact(sock, 4))[0]
    channels = struct.unpack('i', recv_exact(sock, 4))[0]

    left_size = struct.unpack('i', recv_exact(sock, 4))[0]
    right_size = struct.unpack('i', recv_exact(sock, 4))[0]

    left_bytes = recv_exact(sock, left_size)
    right_bytes = recv_exact(sock, right_size)

    left_img = np.frombuffer(
        left_bytes,
        dtype=np.uint8
    ).reshape((height, width, channels))

    right_img = np.frombuffer(
        right_bytes,
        dtype=np.uint8
    ).reshape((height, width, channels))

    left_img = cv2.flip(left_img, 0)
    right_img = cv2.flip(right_img, 0)

    left_img = np.clip((left_img / 255.0) ** (1/2.2), 0, 1)
    right_img = np.clip((right_img / 255.0) ** (1/2.2), 0, 1)

    left_img = (left_img * 255).astype(np.uint8)
    right_img = (right_img * 255).astype(np.uint8)

    # Unity RGB -> OpenCV BGR
    left_img = cv2.cvtColor(left_img, cv2.COLOR_RGB2BGR)
    right_img = cv2.cvtColor(right_img, cv2.COLOR_RGB2BGR)

    cv2.imshow("Left", left_img)
    cv2.imshow("Right", right_img)

    if cv2.waitKey(1) & 0xFF == 27:
        break

    print("Frame received.")

    time.sleep(0.01)

sock.sendall(END_FRAME)
sock.close()
cv2.destroyAllWindows()