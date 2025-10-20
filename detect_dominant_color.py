
import cv2
import numpy as np
from picamera2 import Picamera2
import time
import RPi.GPIO as GPIO #imports the GPIO library to control the GPIO pins on the raspi
import time #imports time library to control time aspects

picam2 = Picamera2()

config = picam2.create_preview_configuration()
picam2.configure(config)

picam2.start()
time.sleep(2)

print("Color detection started. Press Ctrl+C to exit.")

red_pin = 17
green_pin = 27

GPIO.setmode(GPIO.BCM) #Tells raspi we're using the raspi GPIO numbering system, not the physical pin numbers
GPIO.setup(red_pin, GPIO.OUT) #Tells the raspi that the red pin 17 is an output pin
GPIO.setup(green_pin, GPIO.OUT) #Sets the GPIO27 pin as an output



try:
    while True:
        
        frame = picam2.capture_array()
        frame_bgr = cv2.cvtColor(frame, cv2.COLOR_RGB2BGR)
        
        hsv = cv2.cvtColor(frame_bgr, cv2.COLOR_BGR2HSV)
        
        lower_green = np.array([35, 40, 40])
        upper_green = np.array([85, 255, 255])
        
        lower_red1 = np.array([0, 40, 40])
        upper_red1 = np.array([10, 255, 255])
        
        lower_red2 = np.array([170, 40, 40])
        upper_red2 = np.array([179, 255, 255])
        
        mask_green = cv2.inRange(hsv, lower_green, upper_green)
        
        mask_red1 = cv2.inRange(hsv, lower_red1, upper_red1)
        mask_red2 = cv2.inRange(hsv, lower_red2, upper_red2)
        
        mask_red = cv2.bitwise_or(mask_red1, mask_red2)
        
        green_pixels = cv2.countNonZero(mask_green)
        red_pixels = cv2.countNonZero(mask_red)
        
        if green_pixels > red_pixels and green_pixels > 1000:          
            dominant_color = "Green"
            print(f"Dominant Color: GREEN (Green: {green_pixels}, Red: {red_pixels})")
            GPIO.output(green_pin, GPIO.HIGH)
            GPIO.output(red_pin, GPIO.LOW)
            
        elif red_pixels > green_pixels and red_pixels > 1000:
            dominant_color = "Red"
            print(f"Dominant Color: RED (Red: {red_pixels}, and Green: {green_pixels})")
            GPIO.output(red_pin, GPIO.HIGH)
            GPIO.output(green_pin, GPIO.LOW)
        
        else:
            dominant_color = "None"
            print(f"No dominant color (Green : {green_pixels}, Red : {red_pixels})")
            GPIO.output(green_pin, GPIO.LOW)
            GPIO.output(red_pin, GPIO.LOW)
            
        display_frame = frame_bgr.copy()
        
        cv2.putText(display_frame, f"Dominant: {dominant_color}",
                    (10, 30),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    0.7,
                    (0, 255, 0),
                    2)
        
        cv2.putText(display_frame, f"Green: {green_pixels}",
                    (10, 70),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    0.7,
                    (0, 255, 0),
                    2)
        
        cv2.putText(display_frame, f"Red: {red_pixels}",
                    (10, 110),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    0.7,
                    (0, 0, 255),
                    2)
        
        cv2.imshow("Color Detection", display_frame)
        
        cv2.imshow("Green Mask", mask_green)
        cv2.imshow("Red Mask", mask_red)
        
        if cv2.waitKey(1) & 0xFF == ord('q'):
            break
        
        time.sleep(0.1)
        
except KeyboardInterrupt:
    print("\nExiting...")
    
finally:
    picam2.stop()
    cv2.destroyAllWindows()
    print("Camera stopped and windows closed.")
        
            
        
        
        
        
        
