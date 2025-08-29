import speech_recognition as sr
import pyttsx3
import cv2
import paho.mqtt.client as mqtt
import time

# Initialize AI Voice Assistant
engine = pyttsx3.init()
recognizer = sr.Recognizer()

# MQTT for IoT devices
client = mqtt.Client()
client.connect("broker.hivemq.com", 1883, 60)

# Speak function
def speak(text):
    engine.say(text)
    engine.runAndWait()

# Control device via MQTT
def control_device(device, state):
    topic = f"home/{device}"
    client.publish(topic, state)
    print(f"{device} -> {state}")
    speak(f"{device} turned {state}")

# CCTV Monitoring (AI Security)
def monitor_cctv():
    cam = cv2.VideoCapture(0)  # Default webcam
    face_cascade = cv2.CascadeClassifier(cv2.data.haarcascades + "haarcascade_frontalface_default.xml")

    while True:
        ret, frame = cam.read()
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        faces = face_cascade.detectMultiScale(gray, 1.3, 5)

        # Draw rectangle if face detected
        for (x, y, w, h) in faces:
            cv2.rectangle(frame, (x, y), (x+w, y+h), (255, 0, 0), 2)
            speak("Face detected in CCTV feed")
            print("Intruder Alert!")

        cv2.imshow("CCTV Camera", frame)

        if cv2.waitKey(1) & 0xFF == ord('q'):
            break

    cam.release()
    cv2.destroyAllWindows()

# Main loop
speak("Smart Home AI System is now active")

while True:
    try:
        with sr.Microphone() as source:
            print("Listening...")
            audio = recognizer.listen(source)
            command = recognizer.recognize_google(audio).lower()
            print("Command:", command)

            # Device Control
            if "light on" in command:
                control_device("light", "ON")
            elif "light off" in command:
                control_device("light", "OFF")
            elif "fan on" in command:
                control_device("fan", "ON")
            elif "fan off" in command:
                control_device("fan", "OFF")
            elif "ac on" in command:
                control_device("ac", "ON")
            elif "ac off" in command:
                control_device("ac", "OFF")

            # CCTV Activation
            elif "cctv" in command or "camera" in command:
                speak("Activating CCTV monitoring")
                monitor_cctv()

            elif "exit" in command:
                speak("Shutting down system. Goodbye.")
                break
            else:
                speak("Sorry, I didn’t understand that command")

    except Exception as e:
        print("Error:", e)
        speak("Please repeat your command")

