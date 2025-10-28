"""
LEGACY CODE - DO NOT USE IN PRODUCTION
This file is kept for reference only. It contains the original implementation
with hardcoded credentials (now removed for security).

USE src/main.py INSTEAD - it uses environment variables and proper configuration management.
"""

import cv2
import boto3
from ultralytics import YOLO
from twilio.rest import Client
import time
import random
import os
from concurrent.futures import ThreadPoolExecutor

# AWS S3 Configuration
# WARNING: This is legacy code with hardcoded credentials REMOVED for security
# Please use the new src/main.py with environment variables instead
s3 = boto3.resource(
    's3',
    aws_access_key_id='YOUR_AWS_ACCESS_KEY',
    aws_secret_access_key='YOUR_AWS_SECRET_KEY',
    region_name='eu-north-1'
)

# Twilio account details
# WARNING: Credentials removed - use environment variables
account_sid = 'YOUR_TWILIO_ACCOUNT_SID'
auth_token = 'YOUR_TWILIO_AUTH_TOKEN'
client = Client(account_sid, auth_token)

# Loading YOLO model
model = YOLO('best (1).pt')

def open_camera(option=None):
    if option is None:
        print("Where would you like to run the code?:")
        option = int(input("1. Webcam\t2. External Camera\t3. CCTV: "))

    if option == 1:
        return cv2.VideoCapture(0)
    elif option == 2:
        return cv2.VideoCapture(1)
    elif option == 3:
        name = input("Enter the name of the camera: ")
        password = input("Enter the password of the camera: ")
        ipadress = input("Enter the IP Address of the camera: ")
        url = f'rtsp://{name}:{password}@{ipadress}:554'
        print("Trying to connect to " + url + "...............")
        return cv2.VideoCapture(url)
    else:
        print("Invalid option selected!")
        return None

def save_and_upload_screenshot(frame, screenshot_count):
    try:
        # Generate a random file name
        name = random.choice("abcdefghijklmnopqrstuvwxyz")
        screenshot_file = f'{name}_{screenshot_count}.png'
        screenshot_path = os.path.join('screenshot', screenshot_file)
        
        # Save the screenshot
        cv2.imwrite(screenshot_path, frame)
        print(f"Screenshot saved: {screenshot_path}")
        
        # Upload the screenshot to S3
        destination_key = f'screenshots/{screenshot_file}'
        s3.meta.client.upload_file(screenshot_path, 'ssforweapon', destination_key)
        print(f"Uploaded {screenshot_path} to S3 bucket.")
        public_url = f"https://ssforweapon.s3.eu-north-1.amazonaws.com/{destination_key}"
        return public_url
    except Exception as e:
        print(f"Exception in save_and_upload_screenshot: {e}")
        return None

def send_alert(public_url):
    if public_url:
        try:
            message = client.messages.create(
                from_='+12565307588',
                body=f'Weapon detected! View the image here: {public_url}',
                to='+917013435506'
            )
            print(f"Message sent with SID: {message.sid}")
        except Exception as e:
            print(f"Error sending message: {e}")

def main():
    camera_options = []
    
    # Ask the user how many cameras they want to use
    num_cameras = int(input("Enter the number of cameras you want to open: "))

    # Open each camera based on user selection
    for i in range(num_cameras):
        print(f"\nSelect option for camera {i + 1}:")
        camera = open_camera()
        if camera and camera.isOpened():
            camera_options.append(camera)
        else:
            print(f"Error: Camera {i + 1} could not be opened.")

    if not camera_options:
        print("No cameras were opened successfully. Exiting.")
        return
    
    # Counter and reset logic for screenshots
    screenshot_count = 0
    max_screenshots = 5
    taking_screenshots = True
    time_interval = 1 * 60  # 1 minute in seconds
    last_reset_time = time.time()  # Track the time when the last reset happened

    # ThreadPoolExecutor for handling time-consuming tasks
    executor = ThreadPoolExecutor(max_workers=2)

    while True:
        for idx, cap in enumerate(camera_options):
            try:
                ret, frame = cap.read()
                if not ret:
                    print(f"Error reading frame from Camera {idx + 1}. Attempting to reconnect...")
                    cap.release()
                    camera_options[idx] = open_camera()
                    if not camera_options[idx] or not camera_options[idx].isOpened():
                        print(f"Failed to reconnect Camera {idx + 1}.")
                        continue

                # Flip the frame if using the webcam
                if cap.get(cv2.CAP_PROP_POS_FRAMES) == 0:  # Only flip for webcam
                    frame = cv2.flip(frame, 1)

                # Resize the entire frame to 1024 pixels in width while maintaining the aspect ratio
                new_width = 1024
                aspect_ratio = frame.shape[0] / frame.shape[1]
                resized_frame = cv2.resize(frame, (new_width, int(new_width * aspect_ratio)))

                # Check if the interval has passed since the last reset
                current_time = time.time()
                if current_time - last_reset_time >= time_interval:
                    screenshot_count = 0
                    taking_screenshots = True
                    last_reset_time = current_time  # Reset the timer
                    print("Screenshot counter reset.")

                # Run the model on the current frame
                results = model(resized_frame, conf=0.5)

                # Reset the detection flag for each frame
                gun_detected = False
                human_detected = False

                # Check if results contain detections
                for result in results:
                    for box in result.boxes:
                        x1, y1, x2, y2 = map(int, box.xyxy[0])
                        label = result.names[int(box.cls[0])]
                        confidence = box.conf[0]

                        # Set bounding box color based on detection
                        if label == 'people-arm':  # Assuming 'people-arm' is the correct label in your model
                            gun_detected = True
                            color = (0, 0, 255)  # Red for weapon detection
                        elif label == 'human':
                            human_detected = True
                            color = (0, 255, 0)  # Green for human detection
                        else:
                            color = (0, 255, 0)  # Green for other objects

                        # Draw the bounding box and label on the frame
                        cv2.rectangle(resized_frame, (x1, y1), (x2, y2), color, 2)
                        cv2.putText(resized_frame, f'{label} {confidence:.2f}', (max(0, x1), max(35, y1)),
                                    cv2.FONT_HERSHEY_SIMPLEX, 1, color, 2)

                # If a gun and human are detected and the screenshot limit has not been reached
                if gun_detected and human_detected and taking_screenshots:
                    screenshot_count += 1
                    
                    # Offload the saving, uploading, and sending tasks to another thread
                    future = executor.submit(save_and_upload_screenshot, resized_frame, screenshot_count)
                    future.add_done_callback(lambda x: send_alert(x.result()))

                    # If the screenshot limit is reached, stop taking screenshots
                    if screenshot_count >= max_screenshots:
                        taking_screenshots = False
                        print("Maximum number of screenshots reached. Pausing screenshot capture.")
                
                # Display the frame
                cv2.imshow(f'Camera {idx + 1}', resized_frame)

                if cv2.waitKey(1) & 0xFF == ord('q'):
                    break  # Break the inner loop to stop processing this camera feed

            except Exception as e:
                print(f"Exception in processing camera {idx + 1}: {e}")

        # Break the outer loop if 'q' is pressed (stop processing all cameras)
        if cv2.waitKey(1) & 0xFF == ord('q'):
            break

    # Release all cameras and close windows
    for cap in camera_options:
        cap.release()
cv2.destroyAllWindows()

if __name__ == "__main__":
    main()
