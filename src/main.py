"""
NEX-I Weapon Detection System
Real-time weapon detection using YOLOv8 with multi-camera support
"""

import cv2
import boto3
from ultralytics import YOLO
from twilio.rest import Client
import time
import random
import os
from concurrent.futures import ThreadPoolExecutor
import sys

# Add parent directory to path for imports
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from config.settings import (
    AWS_ACCESS_KEY_ID, AWS_SECRET_ACCESS_KEY, AWS_REGION, S3_BUCKET_NAME,
    TWILIO_ACCOUNT_SID, TWILIO_AUTH_TOKEN, TWILIO_PHONE_NUMBER, 
    RECIPIENT_PHONE_NUMBER, MODEL_PATH, CONFIDENCE_THRESHOLD,
    MAX_SCREENSHOTS, SCREENSHOT_INTERVAL, SCREENSHOT_DIR,
    validate_config
)


class WeaponDetectionSystem:
    """Main class for weapon detection system"""
    
    def __init__(self):
        """Initialize the weapon detection system"""
        # Validate configuration
        validate_config()
        
        # Initialize AWS S3
        self.s3 = boto3.resource(
            's3',
            aws_access_key_id=AWS_ACCESS_KEY_ID,
            aws_secret_access_key=AWS_SECRET_ACCESS_KEY,
            region_name=AWS_REGION
        )
        
        # Initialize Twilio
        self.twilio_client = Client(TWILIO_ACCOUNT_SID, TWILIO_AUTH_TOKEN)
        
        # Load YOLO model
        print(f"Loading YOLO model from {MODEL_PATH}...")
        self.model = YOLO(MODEL_PATH)
        print("Model loaded successfully!")
        
        # Create screenshot directory if it doesn't exist
        os.makedirs(SCREENSHOT_DIR, exist_ok=True)
        
        # Initialize counters
        self.screenshot_count = 0
        self.taking_screenshots = True
        self.last_reset_time = time.time()
        
        # Thread pool for async operations
        self.executor = ThreadPoolExecutor(max_workers=2)
    
    def open_camera(self, option=None):
        """Open camera based on user selection"""
        if option is None:
            print("\nWhere would you like to run the code?")
            option = int(input("1. Webcam\t2. External Camera\t3. CCTV: "))
        
        if option == 1:
            return cv2.VideoCapture(0)
        elif option == 2:
            return cv2.VideoCapture(1)
        elif option == 3:
            name = input("Enter the name of the camera: ")
            password = input("Enter the password of the camera: ")
            ip_address = input("Enter the IP Address of the camera: ")
            url = f'rtsp://{name}:{password}@{ip_address}:554'
            print(f"Trying to connect to {url}...")
            return cv2.VideoCapture(url)
        else:
            print("Invalid option selected!")
            return None
    
    def save_and_upload_screenshot(self, frame, screenshot_count):
        """Save screenshot locally and upload to S3"""
        try:
            # Generate a random file name
            name = random.choice("abcdefghijklmnopqrstuvwxyz")
            screenshot_file = f'{name}_{screenshot_count}_{int(time.time())}.png'
            screenshot_path = os.path.join(SCREENSHOT_DIR, screenshot_file)
            
            # Save the screenshot
            cv2.imwrite(screenshot_path, frame)
            print(f"Screenshot saved: {screenshot_path}")
            
            # Upload the screenshot to S3
            destination_key = f'screenshots/{screenshot_file}'
            self.s3.meta.client.upload_file(screenshot_path, S3_BUCKET_NAME, destination_key)
            print(f"Uploaded {screenshot_path} to S3 bucket.")
            
            public_url = f"https://{S3_BUCKET_NAME}.s3.{AWS_REGION}.amazonaws.com/{destination_key}"
            return public_url
        except Exception as e:
            print(f"Exception in save_and_upload_screenshot: {e}")
            return None
    
    def send_alert(self, public_url):
        """Send SMS alert via Twilio"""
        if public_url:
            try:
                message = self.twilio_client.messages.create(
                    from_=TWILIO_PHONE_NUMBER,
                    body=f'⚠️ WEAPON DETECTED! View the image here: {public_url}',
                    to=RECIPIENT_PHONE_NUMBER
                )
                print(f"Alert sent! Message SID: {message.sid}")
            except Exception as e:
                print(f"Error sending message: {e}")
    
    def reset_screenshot_counter(self):
        """Reset screenshot counter after time interval"""
        current_time = time.time()
        if current_time - self.last_reset_time >= SCREENSHOT_INTERVAL:
            self.screenshot_count = 0
            self.taking_screenshots = True
            self.last_reset_time = current_time
            print("Screenshot counter reset.")
    
    def process_frame(self, frame, idx):
        """Process a single frame for detection"""
        # Flip the frame if using the webcam (mirror effect)
        if idx == 0:  # Assuming first camera is webcam
            frame = cv2.flip(frame, 1)
        
        # Resize the frame to 1024 pixels width
        new_width = 1024
        aspect_ratio = frame.shape[0] / frame.shape[1]
        resized_frame = cv2.resize(frame, (new_width, int(new_width * aspect_ratio)))
        
        # Run the model on the current frame
        results = self.model(resized_frame, conf=CONFIDENCE_THRESHOLD)
        
        # Detection flags
        gun_detected = False
        human_detected = False
        
        # Process detections
        for result in results:
            for box in result.boxes:
                x1, y1, x2, y2 = map(int, box.xyxy[0])
                label = result.names[int(box.cls[0])]
                confidence = box.conf[0]
                
                # Set bounding box color based on detection
                if label == 'people-arm':
                    gun_detected = True
                    color = (0, 0, 255)  # Red for weapon detection
                elif label == 'human':
                    human_detected = True
                    color = (0, 255, 0)  # Green for human detection
                else:
                    color = (0, 255, 0)  # Green for other objects
                
                # Draw the bounding box and label
                cv2.rectangle(resized_frame, (x1, y1), (x2, y2), color, 2)
                cv2.putText(resized_frame, f'{label} {confidence:.2f}', 
                           (max(0, x1), max(35, y1)),
                           cv2.FONT_HERSHEY_SIMPLEX, 1, color, 2)
        
        # Handle weapon detection alert
        if gun_detected and human_detected and self.taking_screenshots:
            self.screenshot_count += 1
            
            # Offload saving, uploading, and sending to another thread
            future = self.executor.submit(self.save_and_upload_screenshot, 
                                         resized_frame, self.screenshot_count)
            future.add_done_callback(lambda x: self.send_alert(x.result()))
            
            # Check if screenshot limit reached
            if self.screenshot_count >= MAX_SCREENSHOTS:
                self.taking_screenshots = False
                print("Maximum screenshots reached. Pausing capture.")
        
        return resized_frame
    
    def run(self):
        """Main execution loop"""
        camera_options = []
        
        # Ask user for number of cameras
        num_cameras = int(input("Enter the number of cameras you want to open: "))
        
        # Open each camera
        for i in range(num_cameras):
            print(f"\nSelect option for camera {i + 1}:")
            camera = self.open_camera()
            if camera and camera.isOpened():
                camera_options.append(camera)
                print(f"Camera {i + 1} opened successfully!")
            else:
                print(f"Error: Camera {i + 1} could not be opened.")
        
        if not camera_options:
            print("No cameras were opened successfully. Exiting.")
            return
        
        print("\n🚀 Starting weapon detection system...")
        print("Press 'q' to quit\n")
        
        # Main detection loop
        try:
            while True:
                for idx, cap in enumerate(camera_options):
                    try:
                        ret, frame = cap.read()
                        if not ret:
                            print(f"Error reading from Camera {idx + 1}. Attempting reconnect...")
                            cap.release()
                            camera_options[idx] = self.open_camera()
                            if not camera_options[idx] or not camera_options[idx].isOpened():
                                print(f"Failed to reconnect Camera {idx + 1}.")
                                continue
                        
                        # Reset counter if interval passed
                        self.reset_screenshot_counter()
                        
                        # Process the frame
                        processed_frame = self.process_frame(frame, idx)
                        
                        # Display the frame
                        cv2.imshow(f'Camera {idx + 1} - NEX-I Detection', processed_frame)
                        
                        if cv2.waitKey(1) & 0xFF == ord('q'):
                            break
                    
                    except Exception as e:
                        print(f"Exception processing camera {idx + 1}: {e}")
                
                # Break outer loop if 'q' pressed
                if cv2.waitKey(1) & 0xFF == ord('q'):
                    break
        
        finally:
            # Cleanup
            print("\n🛑 Shutting down system...")
            for cap in camera_options:
                cap.release()
            cv2.destroyAllWindows()
            self.executor.shutdown(wait=True)
            print("System shutdown complete.")


def main():
    """Entry point for the application"""
    try:
        system = WeaponDetectionSystem()
        system.run()
    except KeyboardInterrupt:
        print("\n\n⚠️  Interrupted by user. Shutting down...")
    except Exception as e:
        print(f"\n❌ Error: {e}")
        raise


if __name__ == "__main__":
    main()
