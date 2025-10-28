# 🛡️ NEX-I: Intelligent Weapon Detection System

<div align="center">

![Python](https://img.shields.io/badge/Python-3.8+-blue.svg)
![YOLOv8](https://img.shields.io/badge/YOLOv8-8.0.196-green.svg)
![License](https://img.shields.io/badge/License-MIT-yellow.svg)
![Status](https://img.shields.io/badge/Status-Active-success.svg)

**Real-time weapon detection system using YOLOv8 deep learning with multi-camera support, cloud storage, and instant SMS alerts.**

[Features](#-features) • [Installation](#-installation) • [Usage](#-usage) • [Architecture](#-architecture) • [Configuration](#-configuration)

</div>

---

## 📋 Table of Contents

- [Overview](#-overview)
- [Features](#-features)
- [System Architecture](#-system-architecture)
- [Installation](#-installation)
- [Configuration](#-configuration)
- [Usage](#-usage)
- [Model Information](#-model-information)
- [Project Structure](#-project-structure)
- [How It Works](#-how-it-works)
- [Security Considerations](#-security-considerations)
- [Troubleshooting](#-troubleshooting)
- [Contributing](#-contributing)
- [License](#-license)

---

## 🎯 Overview

**NEX-I** (Next-Generation Intelligent System) is an advanced computer vision-based weapon detection system that provides real-time monitoring and alerting capabilities. It leverages YOLOv8 deep learning architecture to detect armed individuals across multiple camera feeds simultaneously.

### Key Capabilities

- ✅ **Multi-Camera Support**: Monitor multiple feeds (webcam, external cameras, CCTV)
- ✅ **Real-Time Detection**: Instant weapon identification with bounding boxes
- ✅ **Smart Alerting**: SMS notifications with cloud-hosted evidence images
- ✅ **Cloud Integration**: Automatic screenshot upload to AWS S3
- ✅ **Rate Limiting**: Intelligent screenshot management (5 per minute)
- ✅ **High Accuracy**: 84.1% precision, 74.3% recall

---

## ✨ Features

### 🎥 Multi-Source Camera Input
- **Webcam**: Built-in laptop camera support
- **External USB Camera**: Additional camera devices
- **CCTV/IP Cameras**: RTSP stream integration

### 🤖 AI-Powered Detection
- **YOLOv8 Architecture**: State-of-the-art object detection
- **Dual Class Detection**:
  - `human`: Regular person detection (green bounding box)
  - `people-arm`: Armed person detection (red bounding box)
- **Configurable Confidence**: Default 50% threshold

### 📸 Smart Screenshot System
- **Automatic Capture**: Triggered when weapon + human detected together
- **Rate Limiting**: Maximum 5 screenshots per minute
- **Auto-Reset**: Counter resets every 60 seconds

### ☁️ Cloud Storage (AWS S3)
- Automatic upload to S3 bucket
- Public URL generation for instant access
- Organized storage in `screenshots/` folder

### 📱 SMS Alerting (Twilio)
- Instant SMS notifications
- Includes direct link to evidence image
- Customizable recipient phone number

### ⚡ Performance Optimizations
- **Async Processing**: ThreadPoolExecutor for non-blocking operations
- **Frame Resizing**: Standardized 1024px width processing
- **Auto-Reconnect**: Handles camera disconnections gracefully

---

## 🏗️ System Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                    NEX-I Detection System                    │
└─────────────────────────────────────────────────────────────┘
                              │
                ┌─────────────┴─────────────┐
                │                           │
        ┌───────▼────────┐         ┌───────▼────────┐
        │  Camera Input  │         │  YOLOv8 Model  │
        │  Multi-Source  │         │  (best.pt)     │
        └───────┬────────┘         └───────┬────────┘
                │                           │
                └─────────────┬─────────────┘
                              │
                    ┌─────────▼──────────┐
                    │  Detection Engine  │
                    │   (Confidence: 50%) │
                    └─────────┬──────────┘
                              │
                    ┌─────────▼──────────┐
                    │   Alert Trigger    │
                    │  (Weapon + Human)  │
                    └─────────┬──────────┘
                              │
                ┌─────────────┼─────────────┐
                │             │             │
        ┌───────▼───────┐ ┌──▼────┐ ┌─────▼──────┐
        │ Local Storage │ │ AWS S3 │ │   Twilio   │
        │  (Screenshot) │ │ Upload │ │ SMS Alert  │
        └───────────────┘ └────────┘ └────────────┘
```

---

## 🚀 Installation

### Prerequisites

- Python 3.8 or higher
- pip package manager
- AWS Account (for S3 storage)
- Twilio Account (for SMS alerts)
- Webcam/CCTV access

### Step 1: Clone the Repository

```bash
git clone https://github.com/10abdulmoid/NEXI.git
cd NEXI
```

### Step 2: Install Dependencies

```bash
pip install -r requirements.txt
```

### Step 3: Download the Model

Place your trained YOLOv8 model file in the `models/` directory:

```bash
# Rename your model file to 'best.pt'
cp path/to/your/model.pt models/best.pt
```

### Step 4: Configure Environment Variables

```bash
# Copy the example environment file
cp .env.example .env

# Edit .env with your credentials
nano .env
```

---

## ⚙️ Configuration

### Environment Variables

Create a `.env` file in the root directory with the following variables:

```bash
# AWS S3 Configuration
AWS_ACCESS_KEY_ID=your_aws_access_key_id
AWS_SECRET_ACCESS_KEY=your_aws_secret_access_key
AWS_REGION=eu-north-1
S3_BUCKET_NAME=your_bucket_name

# Twilio Configuration
TWILIO_ACCOUNT_SID=your_account_sid
TWILIO_AUTH_TOKEN=your_auth_token
TWILIO_PHONE_NUMBER=+1234567890
RECIPIENT_PHONE_NUMBER=+1234567890

# Model Configuration
MODEL_PATH=models/best.pt
CONFIDENCE_THRESHOLD=0.5

# Screenshot Configuration
MAX_SCREENSHOTS=5
SCREENSHOT_INTERVAL=60
SCREENSHOT_DIR=screenshots
```

### AWS S3 Setup

1. Create an S3 bucket in AWS Console
2. Set bucket permissions for public read access (for image URLs)
3. Create IAM user with S3 upload permissions
4. Generate access keys and add to `.env`

### Twilio Setup

1. Sign up at [Twilio](https://www.twilio.com/)
2. Get a Twilio phone number
3. Copy Account SID and Auth Token
4. Add credentials to `.env`

---

## 💻 Usage

### Basic Usage

```bash
python src/main.py
```

### Interactive Setup

1. **Select Number of Cameras**: Enter how many cameras you want to monitor
2. **For Each Camera, Choose Type**:
   - `1` - Webcam (laptop camera)
   - `2` - External USB camera
   - `3` - CCTV (requires RTSP URL)
3. **Monitor Live Feeds**: Watch real-time detection across all cameras
4. **Exit**: Press `q` to quit

### Example RTSP URL Format

For CCTV cameras:
```
rtsp://username:password@192.168.1.100:554
```

### Running Multiple Cameras

```bash
# Example: Running 2 cameras
Enter the number of cameras: 2

Select option for camera 1:
1. Webcam    2. External Camera    3. CCTV: 1

Select option for camera 2:
1. Webcam    2. External Camera    3. CCTV: 3
Enter the name of the camera: admin
Enter the password: password123
Enter the IP Address: 192.168.1.100
```

---

## 🧠 Model Information

### YOLOv8 Detection Model

| Metric | Value |
|--------|-------|
| **Architecture** | YOLOv8 Detection Model |
| **Parameters** | 3,011,238 |
| **Version** | 8.0.196 |
| **Training Date** | August 1, 2024 |

### Detection Classes

1. **`human`** (Class 0): Regular person without weapons
2. **`people-arm`** (Class 1): Person carrying/holding weapons

### Performance Metrics

| Metric | Score |
|--------|-------|
| **Precision** | 84.1% |
| **Recall** | 74.3% |
| **mAP50** | 79.8% |
| **mAP50-95** | 55.5% |
| **Box Loss** | 0.996 |
| **Classification Loss** | 0.670 |

---

## 📁 Project Structure

```
NEXI/
│
├── src/
│   └── main.py                 # Main application script
│
├── config/
│   └── settings.py             # Configuration management
│
├── models/
│   ├── .gitkeep
│   └── best.pt                 # YOLOv8 model (add manually)
│
├── screenshots/                # Captured weapon detection screenshots
│   └── .gitkeep
│
├── docs/                       # Additional documentation
│
├── .env.example                # Example environment variables
├── .gitignore                  # Git ignore rules
├── requirements.txt            # Python dependencies
├── README.md                   # This file
└── LICENSE                     # License file
```

---

## 🔄 How It Works

### Detection Pipeline

1. **Frame Capture**: System captures frames from all active cameras
2. **Preprocessing**: Frames resized to 1024px width for consistent processing
3. **YOLO Inference**: Model runs detection with 50% confidence threshold
4. **Classification**: Identifies `human` and `people-arm` objects
5. **Alert Condition**: Triggers when BOTH weapon AND human detected in same frame
6. **Screenshot**: Captures frame and saves locally
7. **Cloud Upload**: Uploads to AWS S3 bucket
8. **SMS Alert**: Sends notification with image URL via Twilio
9. **Rate Limiting**: Enforces 5 screenshots per minute limit
10. **Display**: Shows live feed with bounding boxes

### Bounding Box Colors

- 🟢 **Green**: Human detected (no weapon)
- 🔴 **Red**: Armed person detected (weapon present)

---

## 🔒 Security Considerations

### ⚠️ Important Security Notes

1. **Never Commit `.env` File**: Contains sensitive credentials
2. **Use Environment Variables**: Never hardcode API keys in source code
3. **Restrict S3 Bucket Access**: Set appropriate IAM policies
4. **Secure RTSP Streams**: Use strong passwords for IP cameras
5. **Rotate Credentials Regularly**: Change keys periodically

### Best Practices

- Keep `.env` in `.gitignore`
- Use AWS IAM roles when possible
- Enable MFA on AWS and Twilio accounts
- Monitor S3 bucket access logs
- Use HTTPS for all API communications

---

## 🐛 Troubleshooting

### Common Issues

#### Camera Not Opening

```bash
Error: Camera could not be opened
```
**Solution**: Check camera permissions, ensure no other app is using it

#### Model Not Found

```bash
FileNotFoundError: models/best.pt not found
```
**Solution**: Place your YOLOv8 model in `models/` directory

#### AWS Upload Failed

```bash
Exception in save_and_upload_screenshot: NoCredentialsError
```
**Solution**: Verify AWS credentials in `.env` file

#### Twilio SMS Failed

```bash
Error sending message: Unable to create record
```
**Solution**: Check Twilio credentials and phone number format

#### Low Detection Accuracy

**Solution**: 
- Adjust `CONFIDENCE_THRESHOLD` in `.env`
- Ensure good lighting conditions
- Check camera positioning

---

## 🤝 Contributing

Contributions are welcome! Please follow these steps:

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/AmazingFeature`)
3. Commit your changes (`git commit -m 'Add some AmazingFeature'`)
4. Push to the branch (`git push origin feature/AmazingFeature`)
5. Open a Pull Request

---

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

---

## 👥 Authors

- **Abdul Moid** - [@10abdulmoid](https://github.com/10abdulmoid)

---

## 🙏 Acknowledgments

- YOLOv8 by [Ultralytics](https://github.com/ultralytics/ultralytics)
- OpenCV community
- AWS and Twilio for cloud services

---

## 📞 Support

For issues and questions:
- Open an issue on [GitHub](https://github.com/10abdulmoid/NEXI/issues)
- Contact: 10abdulmoid@gmail.com
- 

---

<div align="center">

**⭐ Star this repository if you find it useful!**

Made with ❤️ by Abdul Moid

</div>
