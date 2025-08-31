# Hand Gesture Cursor Control

A Python application that uses computer vision to control your mouse cursor with hand gestures through your webcam.

## Features

- **Mouse Movement**: Move cursor by pointing with your index finger
- **Click**: Bring index and middle fingertips close together
- **Scroll**: Use single finger (index or middle) vertical movement to scroll

## Requirements

- Python 3.7+
- Webcam
- Required packages (see requirements.txt)

## Installation

1. Clone this repository:
```bash
git clone https://github.com/yourusername/cursor-control-hg.git
cd cursor-control-hg
```

2. Install dependencies:
```bash
pip install -r requirements.txt
```

## Usage

Run the application:
```bash
python hand_gestures.py
```

- Press 'q' to quit the application
- Ensure good lighting for better hand detection
- Keep your hand within the camera frame

## Gestures

- **Move Cursor**: Point with your index finger
- **Click**: Bring index and middle fingertips together (hold for stability)
- **Scroll**: Move single finger (index or middle) up/down

## Dependencies

- OpenCV (cv2)
- MediaPipe
- PyAutoGUI

## License

MIT License