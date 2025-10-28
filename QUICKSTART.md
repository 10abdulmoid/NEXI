# NEX-I Quick Reference

## 🚀 Quick Start

```bash
# Clone and setup
git clone https://github.com/10abdulmoid/NEXI.git
cd NEXI
pip install -r requirements.txt

# Configure
cp .env.example .env
# Edit .env with your credentials

# Add model
cp your_model.pt models/best.pt

# Run
python src/main.py
```

## 📂 Project Structure

```
NEXI/
├── src/
│   ├── main.py              # Main application (USE THIS)
│   └── withoutalarm_legacy.py  # Legacy code (reference only)
├── config/
│   └── settings.py          # Configuration loader
├── models/
│   └── best.pt              # YOLOv8 model (add manually)
├── screenshots/             # Captured images
├── docs/
│   ├── INSTALLATION.md      # Detailed installation guide
│   └── USAGE.md            # Detailed usage guide
├── .env                     # Your credentials (DO NOT COMMIT)
├── .env.example            # Template for .env
├── requirements.txt        # Python dependencies
├── README.md              # Main documentation
└── CONTRIBUTING.md        # Contribution guidelines
```

## ⚙️ Configuration (.env)

```bash
# Required
AWS_ACCESS_KEY_ID=your_key
AWS_SECRET_ACCESS_KEY=your_secret
TWILIO_ACCOUNT_SID=your_sid
TWILIO_AUTH_TOKEN=your_token
TWILIO_PHONE_NUMBER=+1234567890
RECIPIENT_PHONE_NUMBER=+1234567890

# Optional (with defaults)
MODEL_PATH=models/best.pt
CONFIDENCE_THRESHOLD=0.5
MAX_SCREENSHOTS=5
SCREENSHOT_INTERVAL=60
```

## 🎥 Camera Options

| Option | Description | Example |
|--------|-------------|---------|
| 1 | Webcam | Built-in laptop camera |
| 2 | External | USB camera |
| 3 | CCTV | RTSP stream: `rtsp://user:pass@ip:554` |

## 🎯 Detection Classes

- **human** (green box) - Person without weapon
- **people-arm** (red box) - Armed person

## 🔔 Alert Conditions

Alert triggers when ALL of these are true:
1. ✅ Weapon detected (`people-arm`)
2. ✅ Human detected (`human`)
3. ✅ Both in same frame
4. ✅ Screenshot count < MAX_SCREENSHOTS

## 🎨 Bounding Box Colors

- 🟢 Green = Human (no threat)
- 🔴 Red = Armed person (threat detected)

## ⌨️ Keyboard Controls

- `q` - Quit application
- `Ctrl+C` - Force stop

## 📊 Model Performance

| Metric | Value |
|--------|-------|
| Precision | 84.1% |
| Recall | 74.3% |
| mAP50 | 79.8% |
| Parameters | 3M |

## 🔧 Common Commands

```bash
# Install dependencies
pip install -r requirements.txt

# Run application
python src/main.py

# Check git status
git status

# Pull latest changes
git pull origin main
```

## 🐛 Troubleshooting

| Problem | Solution |
|---------|----------|
| Camera not opening | Check permissions, ensure no other app using it |
| Model not found | Place model in `models/best.pt` |
| No SMS alerts | Verify Twilio credentials in `.env` |
| Upload failed | Check AWS credentials and S3 bucket name |
| Low FPS | Reduce number of cameras or frame size |

## 📱 SMS Format

```
⚠️ WEAPON DETECTED! 
View the image here: https://bucket.s3.region.amazonaws.com/screenshots/image.png
```

## 🔐 Security Checklist

- [ ] Never commit `.env` file
- [ ] Rotate AWS/Twilio credentials regularly
- [ ] Use IAM roles when possible
- [ ] Secure RTSP streams with strong passwords
- [ ] Monitor S3 bucket access logs

## 🔗 Important Links

- Repository: https://github.com/10abdulmoid/NEXI
- Issues: https://github.com/10abdulmoid/NEXI/issues
- AWS Console: https://console.aws.amazon.com/
- Twilio Console: https://console.twilio.com/

## 📚 Documentation

- [README.md](README.md) - Complete documentation
- [INSTALLATION.md](docs/INSTALLATION.md) - Installation guide
- [USAGE.md](docs/USAGE.md) - Usage guide
- [CONTRIBUTING.md](CONTRIBUTING.md) - Contributing guide

## 💡 Tips

- Start with 1 camera for testing
- Use confidence threshold 0.5 for balanced detection
- Ensure good lighting for better accuracy
- Position cameras at 30-45° angle
- Test SMS alerts before deployment
- Monitor screenshot storage regularly

## 🆘 Getting Help

1. Check documentation
2. Search existing issues
3. Create new issue with details
4. Include error messages and logs
