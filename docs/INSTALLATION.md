# Installation Guide

## Prerequisites

Before installing NEX-I, ensure you have the following:

### System Requirements
- **Operating System**: Windows 10/11, macOS 10.14+, or Linux (Ubuntu 20.04+)
- **Python**: Version 3.8 or higher
- **RAM**: Minimum 8GB (16GB recommended)
- **Storage**: At least 2GB free space
- **Camera**: Webcam, USB camera, or CCTV with RTSP support

### Required Accounts
1. **AWS Account**: For S3 storage ([Sign up](https://aws.amazon.com/))
2. **Twilio Account**: For SMS alerts ([Sign up](https://www.twilio.com/try-twilio))

---

## Installation Steps

### 1. Clone the Repository

```bash
git clone https://github.com/10abdulmoid/NEXI.git
cd NEXI
```

### 2. Create Virtual Environment (Recommended)

**On macOS/Linux:**
```bash
python3 -m venv venv
source venv/bin/activate
```

**On Windows:**
```bash
python -m venv venv
venv\Scripts\activate
```

### 3. Install Dependencies

```bash
pip install --upgrade pip
pip install -r requirements.txt
```

### 4. Set Up AWS S3

#### Create S3 Bucket:
1. Log in to [AWS Console](https://console.aws.amazon.com/)
2. Navigate to S3 service
3. Click "Create bucket"
4. Choose a unique name (e.g., `nexi-weapon-detection`)
5. Select region (e.g., `eu-north-1`)
6. Disable "Block all public access" (or configure specific permissions)
7. Click "Create bucket"

#### Create IAM User:
1. Navigate to IAM service
2. Click "Users" → "Add users"
3. Username: `nexi-uploader`
4. Select "Access key - Programmatic access"
5. Attach policy: `AmazonS3FullAccess` (or create custom policy)
6. Save the Access Key ID and Secret Access Key

#### Configure Bucket Policy (for public image URLs):
```json
{
    "Version": "2012-10-17",
    "Statement": [
        {
            "Sid": "PublicReadGetObject",
            "Effect": "Allow",
            "Principal": "*",
            "Action": "s3:GetObject",
            "Resource": "arn:aws:s3:::your-bucket-name/screenshots/*"
        }
    ]
}
```

### 5. Set Up Twilio

1. Sign up at [Twilio](https://www.twilio.com/try-twilio)
2. Complete phone verification
3. Get a Twilio phone number:
   - Navigate to Phone Numbers
   - Click "Buy a number"
   - Select a number with SMS capability
4. Copy your credentials from the Console Dashboard:
   - Account SID
   - Auth Token

### 6. Configure Environment Variables

```bash
cp .env.example .env
```

Edit `.env` with your actual credentials:

```bash
# AWS Configuration
AWS_ACCESS_KEY_ID=AKIAIOSFODNN7EXAMPLE
AWS_SECRET_ACCESS_KEY=wJalrXUtnFEMI/K7MDENG/bPxRfiCYEXAMPLEKEY
AWS_REGION=eu-north-1
S3_BUCKET_NAME=nexi-weapon-detection

# Twilio Configuration
TWILIO_ACCOUNT_SID=ACxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx
TWILIO_AUTH_TOKEN=your_auth_token_here
TWILIO_PHONE_NUMBER=+12345678900
RECIPIENT_PHONE_NUMBER=+19876543210

# Model Configuration
MODEL_PATH=models/best.pt
CONFIDENCE_THRESHOLD=0.5

# Screenshot Configuration
MAX_SCREENSHOTS=5
SCREENSHOT_INTERVAL=60
SCREENSHOT_DIR=screenshots
```

### 7. Add YOLO Model

Place your trained YOLOv8 model in the `models/` directory:

```bash
cp /path/to/your/best.pt models/best.pt
```

**Note**: The model file is not included in the repository due to size. You need to:
- Use your own trained model, or
- Download a pre-trained model from the releases page

---

## Verification

Test your installation:

```bash
python src/main.py
```

Expected output:
```
Loading YOLO model from models/best.pt...
Model loaded successfully!
Enter the number of cameras you want to open:
```

---

## Troubleshooting Installation

### Issue: `ModuleNotFoundError: No module named 'cv2'`
**Solution:**
```bash
pip install opencv-python
```

### Issue: `torch` installation fails
**Solution:**
```bash
# For CPU only
pip install torch torchvision --index-url https://download.pytorch.org/whl/cpu

# For CUDA (GPU)
pip install torch torchvision --index-url https://download.pytorch.org/whl/cu118
```

### Issue: `ultralytics` installation errors
**Solution:**
```bash
pip install --upgrade ultralytics
```

### Issue: Permission denied on macOS/Linux
**Solution:**
```bash
sudo pip install -r requirements.txt
# Or use virtual environment (recommended)
```

### Issue: Camera permission denied
**Solution:**
- **macOS**: System Preferences → Security & Privacy → Camera → Enable for Terminal/IDE
- **Windows**: Settings → Privacy → Camera → Allow desktop apps
- **Linux**: Check `/dev/video0` permissions

---

## Next Steps

After successful installation:
1. Read the [Usage Guide](USAGE.md)
2. Configure camera settings
3. Test with a single camera first
4. Review security best practices

---

## Uninstallation

To remove NEX-I:

```bash
# Deactivate virtual environment
deactivate

# Remove project directory
cd ..
rm -rf NEXI

# Optional: Remove AWS resources
# - Delete S3 bucket
# - Remove IAM user
```
