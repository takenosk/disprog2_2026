import cv2

cap = cv2.VideoCapture(1)

while True:

    # １フレームずつ映像を読み込む
    ret, frame = cap.read()

    if not ret:
        break

    frame = cv2.GaussianBlur(frame, (5, 5), 0)
    frame = cv2.Canny(frame, 50, 150)

    cv2.imshow("Camera Test", frame)


    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

cap.release()
cv2.destroyAllWindows()