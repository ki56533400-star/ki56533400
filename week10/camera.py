import cv2
import time
# from picamera2 import Picamera2 # 이 줄은 삭제하거나 주석 처리합니다.

# Haar Cascade XML 파일 로드 (스크립트와 같은 디렉토리에 있어야 합니다)
face_cascade = cv2.CascadeClassifier('haarcascade_frontalface_default.xml')

# 라즈베리파이 카메라 초기화 (0번은 일반적으로 첫 번째 카메라를 의미합니다)
# USB 웹캠 또는 V4L2 CSI 카메라 사용 시 이 방식이 작동할 수 있습니다.
cap = cv2.VideoCapture(0)

# 프레임 크기 설정 (라즈베리파이 성능을 고려하여 낮은 해상도로 설정)
cap.set(cv2.CAP_PROP_FRAME_WIDTH, 640) 
cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)

if not cap.isOpened():
    # 카메라 인덱스 0이 작동하지 않으면 다른 인덱스(예: 1)를 시도해 보세요.
    print("오류: 카메라를 열 수 없습니다. 인덱스 0을 찾을 수 없습니다.")
    exit()

print("카메라가 성공적으로 열렸습니다. 얼굴 감지를 시작합니다.")
print("종료하려면 'q' 키를 누르세요.")

try:
    while True:
        # 프레임 읽기
        ret, frame = cap.read()

        if not ret:
            print("오류: 프레임을 읽을 수 없습니다. 카메라 연결을 확인하세요.")
            break

        # 그레이스케일로 변환
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)

        # 얼굴 감지
        faces = face_cascade.detectMultiScale(
            gray, 
            scaleFactor=1.1, 
            minNeighbors=5, 
            minSize=(30, 30)
        )

        # 감지된 얼굴에 사각형 박스 그리기
        for (x, y, w, h) in faces:
            cv2.rectangle(frame, (x, y), (x+w, y+h), (255, 0, 0), 2) # 파란색 박스

        # 결과 영상 출력
        cv2.imshow('Face Detection (Press Q to quit)', frame)

        # 'q' 키를 누르면 종료
        if cv2.waitKey(1) & 0xFF == ord('q'):
            break

finally:
    # 리소스 해제
    cap.release()
    cv2.destroyAllWindows()
    print("카메라 및 창이 해제되었습니다.")