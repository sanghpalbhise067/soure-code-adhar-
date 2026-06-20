import cv2
import pytesseract
import re
from PIL import Image

# Set tesseract path (Required for Windows)
pytesseract.pytesseract.tesseract_cmd = r"C:\Program Files\Tesseract-OCR\tesseract.exe"

def parse_aadhaar(text):
    """Helper to extract Aadhaar information from raw text string."""
    # Find 12 digits separated by spaces
    aadhaar_number = re.findall(r'\d{4}\s\d{4}\s\d{4}', text)
    
    # Check if we actually found a valid-looking Aadhaar number
    if aadhaar_number:
        dob = re.findall(r'\d{2}/\d{2}/\d{4}', text)
        gender = "Male" if "Male" in text else "Female" if "Female" in text else "Not Found"
        
        name = "Not Found"
        for line in text.split('\n'):
            cleaned = line.strip()
            if len(cleaned) > 3 and not any(c.isdigit() for c in cleaned):
                if "GOVERNMENT" not in cleaned.upper() and "UNIQUE" not in cleaned.upper():
                    name = cleaned
                    break
        
        return {
            "name": name,
            "dob": dob[0] if dob else "Not Found",
            "gender": gender,
            "aadhaar": aadhaar_number[0]
        }
    return None

def main():
    # Start webcam capture stream
    cap = cv2.VideoCapture(0)
    print("Real-time scanner started...")
    print("Hold the Aadhaar card steady in front of the camera.")
    print("Press 'q' to quit.")

    while True:
        ret, frame = cap.read()
        if not ret:
            print("Failed to grab video frame.")
            break

        # Display the live preview window
        cv2.imshow("Aadhaar Scanner Preview", frame)

        # Convert OpenCV frame BGR -> RGB for Tesseract
        rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        pil_img = Image.fromarray(rgb_frame)

        # Run OCR directly on the live memory frame
        text = pytesseract.image_to_string(pil_img)
        data = parse_aadhaar(text)

        # If data is successfully captured, print it immediately
        if data:
            print("\n=== AADHAAR DETECTED ===")
            print(f"Name:    {data['name']}")
            print(f"DOB:     {data['dob']}")
            print(f"Gender:  {data['gender']}")
            print(f"Number:  {data['aadhaar']}")
            print("=========================\n")
            
            # Optional break: remove next line if you want it to keep scanning continuously
            break 

        # Breaking out on 'q' keystroke
        if cv2.waitKey(1) & 0xFF == ord('q'):
            break

    # Clean up processing objects
    cap.release()
    cv2.destroyAllWindows()

if __name__ == "__main__":
    main()