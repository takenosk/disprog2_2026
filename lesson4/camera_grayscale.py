import cv2

cap = cv2.VideoCapture(1)

while True:

    # １フレームずつ映像を読み込む
    ret, frame = cap.read()

    if not ret:
        break

    # グレースケールに変換
    frame = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)

    cv2.imshow("Camera Grayscale", frame)

    if cv2.waitKey(1) & 0xFF == ord('q'):
        break