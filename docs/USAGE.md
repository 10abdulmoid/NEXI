# Usage Guide

## Quick Start

### Basic Command

```bash
python src/main.py
```

---

## Step-by-Step Usage

### 1. Start the Application

```bash
cd NEXI
source venv/bin/activate  # On macOS/Linux
# or
venv\Scripts\activate  # On Windows

python src/main.py
```

### 2. Select Number of Cameras

```
Enter the number of cameras you want to open: 2
```

### 3. Configure Each Camera

For each camera, you'll see:

```
Select option for camera 1:
1. Webcam    2. External Camera    3. CCTV:
```

**Option 1 - Webcam:**
```
1
```
Uses built-in laptop camera.

**Option 2 - External Camera:**
```
2
```
Uses USB-connected camera.

**Option 3 - CCTV:**
```
3
Enter the name of the camera: admin
Enter the password of the camera: password123
Enter the IP Address of the camera: 192.168.1.100
```

### 4. Monitor Live Feeds

- Multiple windows will open, one for each camera
- Green boxes indicate humans
- Red boxes indicate armed persons
- Confidence scores are displayed on each detection

### 5. Automatic Alerts

When a weapon is detected:
1. Screenshot is captured automatically
2. Image uploaded to AWS S3
3. SMS alert sent to configured phone number
4. Console logs the action

### 6. Exit the Application

Press `q` in any camera window to exit gracefully.

---

## Usage Examples

### Example 1: Single Webcam

```bash
$ python src/main.py
Loading YOLO model from models/best.pt...
Model loaded successfully!
Enter the number of cameras you want to open: 1

Select option for camera 1:
1. Webcam    2. External Camera    3. CCTV: 1
Camera 1 opened successfully!

🚀 Starting weapon detection system...
Press 'q' to quit
```

### Example 2: Multiple Cameras (Webcam + CCTV)

```bash
$ python src/main.py
Enter the number of cameras you want to open: 2

Select option for camera 1:
1. Webcam    2. External Camera    3. CCTV: 1

Select option for camera 2:
1. Webcam    2. External Camera    3. CCTV: 3
Enter the name of the camera: admin
Enter the password of the camera: cctv2024
Enter the IP Address of the camera: 192.168.1.105
Trying to connect to rtsp://admin:cctv2024@192.168.1.105:554...
Camera 2 opened successfully!

🚀 Starting weapon detection system...
```

### Example 3: Detection in Action

Console output when weapon detected:

```
Screenshot saved: screenshots/a_1_1730155234.png
Uploaded screenshots/a_1_1730155234.png to S3 bucket.
Alert sent! Message SID: SMxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx
Screenshot saved: screenshots/b_2_1730155236.png
Uploaded screenshots/b_2_1730155236.png to S3 bucket.
Alert sent! Message SID: SMxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx
...
Maximum screenshots reached. Pausing capture.
```

After 60 seconds:
```
Screenshot counter reset.
```

---

## Configuration Options

### Adjust Detection Sensitivity

Edit `.env`:

```bash
# Lower value = more sensitive, more false positives
# Higher value = less sensitive, more accurate
CONFIDENCE_THRESHOLD=0.5  # Default: 50%
```

Recommended values:
- High security areas: `0.7` (70%)
- General monitoring: `0.5` (50%)
- Testing/development: `0.3` (30%)

### Adjust Screenshot Limits

```bash
# Maximum screenshots per interval
MAX_SCREENSHOTS=5

# Time interval in seconds (60 = 1 minute)
SCREENSHOT_INTERVAL=60
```

### Change Screenshot Directory

```bash
SCREENSHOT_DIR=screenshots
# Or use absolute path:
# SCREENSHOT_DIR=/var/log/nexi/screenshots
```

---

## Advanced Usage

### Running as a Background Service

**On Linux (systemd):**

Create `/etc/systemd/system/nexi.service`:

```ini
[Unit]
Description=NEX-I Weapon Detection System
After=network.target

[Service]
Type=simple
User=your_username
WorkingDirectory=/path/to/NEXI
Environment="PATH=/path/to/NEXI/venv/bin"
ExecStart=/path/to/NEXI/venv/bin/python src/main.py
Restart=always
RestartSec=10

[Install]
WantedBy=multi-user.target
```

Enable and start:
```bash
sudo systemctl daemon-reload
sudo systemctl enable nexi
sudo systemctl start nexi
```

### Running in Docker (Coming Soon)

```bash
docker build -t nexi:latest .
docker run -it --device=/dev/video0 nexi:latest
```

### Remote Monitoring

Use SSH with X11 forwarding to view GUI remotely:

```bash
ssh -X user@remote-host
cd NEXI
python src/main.py
```

---

## Understanding Detection Output

### Bounding Box Colors

- **🟢 Green Box**: Human detected (no weapon)
  - Label: `human`
  - Safe condition
  
- **🔴 Red Box**: Armed person detected
  - Label: `people-arm`
  - Alert triggered

### Confidence Score

Displayed as decimal (e.g., `0.87` = 87% confidence):
- `0.5-0.7`: Moderate confidence
- `0.7-0.9`: High confidence
- `0.9-1.0`: Very high confidence

### Alert Trigger Logic

Alert is sent ONLY when:
1. ✅ `people-arm` detected (weapon present)
2. ✅ `human` detected (person present)
3. ✅ Both in the same frame
4. ✅ Screenshot count < MAX_SCREENSHOTS

---

## Best Practices

### Camera Placement

1. **Height**: Mount cameras 8-12 feet high
2. **Angle**: 30-45 degree downward angle
3. **Coverage**: Overlapping fields of view
4. **Lighting**: Ensure good illumination

### Testing Before Deployment

1. Test with single camera first
2. Verify SMS alerts work
3. Check S3 upload success
4. Test camera reconnection
5. Validate detection accuracy

### Performance Optimization

- Close unnecessary applications
- Use wired network for CCTV
- Reduce number of simultaneous cameras if laggy
- Use GPU acceleration if available

### Monitoring

Check logs regularly:
```bash
tail -f nexi.log
```

Monitor AWS S3 usage:
```bash
aws s3 ls s3://your-bucket-name/screenshots/ --recursive
```

---

## Keyboard Shortcuts

| Key | Action |
|-----|--------|
| `q` | Quit application |
| `Ctrl+C` | Force interrupt |

---

## SMS Alert Format

Example message received:

```
⚠️ WEAPON DETECTED! 
View the image here: https://your-bucket.s3.region.amazonaws.com/screenshots/a_1_1730155234.png
```

---

## Troubleshooting Usage Issues

### No Detection Showing

**Check:**
- Model file exists in `models/best.pt`
- Confidence threshold not too high
- Camera feed is clear and well-lit
- Objects are within camera view

### Camera Feed Frozen

**Solution:**
- Check network connection (for CCTV)
- Restart the application
- Verify camera power and connections

### No SMS Alerts

**Check:**
- Twilio credentials in `.env`
- Phone number format (include country code)
- Twilio account balance
- Network connectivity

### Screenshots Not Uploading

**Check:**
- AWS credentials in `.env`
- S3 bucket exists and accessible
- Internet connection
- Disk space available

---

## Getting Help

If you encounter issues:

1. Check the [Troubleshooting](#troubleshooting-usage-issues) section
2. Review logs for error messages
3. Open an issue on [GitHub](https://github.com/10abdulmoid/NEXI/issues)
4. Include:
   - Error message
   - Steps to reproduce
   - System information
   - Configuration (without sensitive data)

---

## Next Steps

- Configure multiple cameras for comprehensive coverage
- Set up monitoring dashboard
- Integrate with security systems
- Train custom model for specific environments
