from ast import Num
from tkinter.tix import Tree
import HandTrackingModule as ht
import cv2 
from SoundPlayerImproved import PlayClass
tipIds = [8, 12, 16, 20]
VELOCITY_THRESHOLD = 0.15

prevY = [[0, 0, 0, 0], [0, 0, 0, 0]]

player = PlayClass()
tipIds = [8, 12 , 16 , 20]
def Moving(Hand = [], HandNo = 0, orientation = False):
    for id in range(0, 4):
        tip_y  = Hand[tipIds[id]][2]
        base_y = Hand[int(tipIds[id]) - 2][2]
        prev_y = prevY[HandNo][id]

        # your original position check
        if tip_y > base_y:
            # velocity calculated from how much finger moved since last frame
            velocity = (tip_y - prev_y) / 30.0
            velocity = max(0.0, min(velocity, 1.0))

            if velocity >= VELOCITY_THRESHOLD:
                player.play(HandNo, id, velocity)
                print(f"Hand No: {HandNo} Finger Id: {id} Velocity: {velocity:.2f}")

        # always update previous Y
        prevY[HandNo][id] = tip_y

wCam, hCam = 640, 480
cap = cv2.VideoCapture(0)
cap.set(3, wCam)
cap.set(4, hCam)
detector =  ht.handDetectore()
FirstHand = []
SecondHand = []
while True:
    ret, img = cap.read()
    img = detector.findHands(img, draw=True)
    if detector.results.multi_hand_landmarks:
        if len(detector.results.multi_hand_landmarks) == 1:
            FirstHand = detector.findPosition(img=img, handNo=0)
            Moving(FirstHand, 0 , False)
        if len(detector.results.multi_hand_landmarks) == 2:
            FirstHand = detector.findPosition(img=img, handNo= 0)
            SecondHand = detector.findPosition(img=img,handNo=1)
            Moving(FirstHand, 0, False)
            Moving(SecondHand, 1 , False)
    cv2.imshow('Image', img)
    if cv2.waitKey(1) == ord('q'):
        break

cap.release()
cv2.destroyAllWindows()