
import cv2
import numpy as np
import os

def extract_lines(image_path, method="binary"):
    """
    이미지에서 노란색 또는 흰색 선을 추출하여 반환합니다.
    노란색 선에 집중하고 흰색 점선 및 노이즈를 제거하도록 HSV와 모폴로지 연산을 조정합니다.
    """
    img = cv2.imread(image_path)
    if img is None:
        print(f"오류: 이미지 파일 '{image_path}'을(를) 로드할 수 없습니다. 경로를 확인하세요.")
        return None, None

    original_img = img.copy()
    hsv_img = cv2.cvtColor(img, cv2.COLOR_BGR2HSV)

    # 1. 흰색 선 추출을 위한 HSV 범위 (매우 밝은 흰색만 잡도록 V값 상향)
    lower_white = np.array([0, 0, 220])    # V 값을 220으로 상향
    upper_white = np.array([255, 30, 255]) # S 값(채도)은 낮게 유지
    white_mask = cv2.inRange(hsv_img, lower_white, upper_white)

    # 2. 노란색 선 추출을 위한 HSV 범위 (더 선명한 노란색만 잡도록 S/V값 상향)
    lower_yellow = np.array([20, 150, 150]) # S, V 값을 150으로 상향
    upper_yellow = np.array([40, 255, 255]) # H(색상) 범위를 20~40으로 조정
    yellow_mask = cv2.inRange(hsv_img, lower_yellow, upper_yellow)

    # 흰색 마스크와 노란색 마스크를 합침
    combined_mask = cv2.bitwise_or(white_mask, yellow_mask)

    # ⭐ 모폴로지 연산: 노이즈(점선)를 먼저 제거합니다.
    kernel = np.ones((5, 5), np.uint8) 
    
    # 1. 열림(OPEN) 연산 먼저: 작은 노이즈와 점선을 제거합니다.
    combined_mask = cv2.morphologyEx(combined_mask, cv2.MORPH_OPEN, kernel, iterations=1)

    # 2. 닫힘(CLOSE) 연산 나중에: 열림 연산 후 남은 (주로 노란) 선을 이어줍니다.
    combined_mask = cv2.morphologyEx(combined_mask, cv2.MORPH_CLOSE, kernel, iterations=1) 

    # --- 처리된 이미지를 저장할 변수 초기화 ---
    processed_img = original_img.copy() 

    if method == "binary":
        # ⭐ "선만 남기고 검게" 처리:
        # 최종 마스크(combined_mask)를 3채널(BGR) 이미지로 변환합니다.
        # 선은 흰색(255), 배경은 검은색(0)이 됩니다.
        processed_img = cv2.cvtColor(combined_mask, cv2.COLOR_GRAY2BGR) 
    
    elif method == "contours":
        # (다른 방법: 윤곽선 그리기)
        contours, _ = cv2.findContours(combined_mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        cv2.drawContours(processed_img, contours, -1, (0, 255, 0), 2)
    
    elif method == "hough":
        # (다른 방법: 허프 변환으로 직선 그리기)
        edges = cv2.Canny(combined_mask, 50, 150) 
        lines = cv2.HoughLinesP(
            edges, 1, np.pi / 180, 
            threshold=30, minLineLength=30, maxLineGap=20
        )
        if lines is not None:
            for line in lines:
                x1, y1, x2, y2 = line[0]
                cv2.line(processed_img, (x1, y1), (x2, y2), (0, 0, 255), 2) 

    return original_img, processed_img

# --- 메인 실행 부분 ---
if __name__ == "__main__":
    # 이미지 파일명을 정확하게 확인하세요. (예: "1.jpg", "2.jpg"...)
    image_files = ["1.jpg", "2.jpg", "3.jpg", "4.jpg"]
    output_dir = "line_extracted_images"
    os.makedirs(output_dir, exist_ok=True) 

    # ⭐ 시각화 방법을 "binary"로 설정
    visualization_method = "binary" 

    print(f"--- 라인 추출 시작 (방법: {visualization_method}) ---")

    for i, img_file in enumerate(image_files):
        # 이미지 파일이 현재 폴더에 있는지 확인
        if not os.path.exists(img_file):
            print(f"❌ 오류: 이미지 파일 '{img_file}'을(를) 찾을 수 없습니다. 건너뜁니다.")
            continue
            
        original, processed = extract_lines(img_file, method=visualization_method)

        if original is not None and processed is not None:
            # 원본 이미지와 처리된 흑백 마스크 이미지를 나란히 합침
            combined_display = np.hstack((original, processed))
            
            output_filename = os.path.join(output_dir, f"line_extracted_{i+1}_{visualization_method}.png")
            cv2.imwrite(output_filename, combined_display)
            print(f"✅ 이미지 '{img_file}' 처리 완료. 결과 파일: {output_filename}")
        else:
            print(f"❌ 이미지 '{img_file}' 처리 실패.")

    print("--- 모든 이미지 처리가 완료되었습니다. 결과는 'line_extracted_images' 폴더에서 확인하세요. ---")