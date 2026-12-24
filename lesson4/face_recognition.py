import cv2
import time

#　正面顔検出用のカスケード分類機を読み込む

cascade_path = cv2.data.haarcascades + "haarcascade_frontalface_default.xml"
face_cascade = cv2.CascadeClassifier(cascade_path)

#　WEBカメラを起動
cap = cv2.VideoCapture(1)

if not cap.isOpened():
    raise Exception("カメラが起動できません")

while True:

    ret, frame = cap.read()

    if not ret:
        break

    #　検出処理向けにグレースケールに変換
    frame = cv2.resize(frame, (0, 0), fx=0.5, fy=0.5)
    gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)

    #　顔を検出
    faces = face_cascade.detectMultiScale(
        gray, 
        scaleFactor=1.1, 
        minNeighbors=5,
        minSize=(30, 30)
    )

    #　検出した顔に短形を描画
    for (x, y, w, h) in faces:
        cv2.rectangle(frame, (x, y), (x + w, y + h), (0, 255, 0), 2)

    cv2.imshow("Face Recognition", frame)

    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

cap.release()
cv2.destroyAllWindows()