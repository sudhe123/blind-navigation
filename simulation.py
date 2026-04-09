import pygame
import cv2
import numpy as np
import time
import subprocess

pygame.init()

# 🔊 WINDOWS VOICE FUNCTION (100% WORKING)
def speak(text):
    subprocess.Popen([
        "powershell",
        "-Command",
        f"Add-Type –AssemblyName System.Speech; "
        f"(New-Object System.Speech.Synthesis.SpeechSynthesizer).Speak('{text}')"
    ])

last_voice = 0

# 🎥 CAMERA
cap = cv2.VideoCapture(0)

# MODEL
net = cv2.dnn.readNetFromCaffe(
    "MobileNetSSD_deploy.prototxt",
    "MobileNetSSD_deploy.caffemodel"
)

CLASSES = ["background","aeroplane","bicycle","bird","boat","bottle",
           "bus","car","cat","chair","cow","diningtable","dog","horse",
           "motorbike","person","pottedplant","sheep","sofa","train","tvmonitor"]

# 🖥️ SCREEN
screen = pygame.display.set_mode((800, 600))

# 🚶 PERSON
user_x, user_y = 400, 500
speed = 1.5

font = pygame.font.SysFont(None, 30)
clock = pygame.time.Clock()

# 🔌 DISTANCE
def get_distance(area):
    if area > 50000:
        return 30
    elif area > 20000:
        return 70
    else:
        return 120

running = True
while running:

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

    ret, frame = cap.read()
    if not ret:
        continue

    (h, w) = frame.shape[:2]

    blob = cv2.dnn.blobFromImage(frame, 0.007843, (300, 300), 127.5)
    net.setInput(blob)
    detections = net.forward()

    message = "Go Straight"
    move_x = 0

    for i in range(detections.shape[2]):
        confidence = detections[0, 0, i, 2]

        if confidence > 0.3:
            idx = int(detections[0, 0, i, 1])
            obj = CLASSES[idx]

            if obj not in ["person", "dog"]:
                continue

            box = detections[0, 0, i, 3:7] * np.array([w, h, w, h])
            (startX, startY, endX, endY) = box.astype("int")

            center_x = (startX + endX) // 2
            area = (endX - startX) * (endY - startY)

            distance = get_distance(area)

            if distance < 60:
                if center_x < w // 2:
                    move_x = 2
                    message = f"{obj} ahead move right"
                else:
                    move_x = -2
                    message = f"{obj} ahead move left"
            else:
                message = f"{obj} ahead"

            break

    # 🚶 Movement
    user_y -= speed
    user_x += move_x

    user_x = max(200, min(user_x, 600))
    user_y = max(100, min(user_y, 500))

    # 🔊 VOICE EVERY 2 SEC (FINAL FIX)
    if time.time() - last_voice > 2:
        speak(message)
        last_voice = time.time()

    # 🎨 DRAW
    screen.fill((180, 180, 180))
    pygame.draw.rect(screen, (50,50,50), (150,50,500,500))

    for y in range(100, 500, 40):
        pygame.draw.rect(screen, (255,255,255), (200,y,10,20))
        pygame.draw.rect(screen, (255,255,255), (600,y,10,20))

    pygame.draw.circle(screen, (0,0,255), (int(user_x), int(user_y)), 15)

    text = font.render(message, True, (0,0,0))
    screen.blit(text, (250, 20))

    pygame.display.update()

    cv2.imshow("Camera", frame)

    if cv2.waitKey(1) == 27:
        break

    clock.tick(60)

cap.release()
cv2.destroyAllWindows()
pygame.quit()