import cv2
import keyboard
import numpy as np


def update_hue(val):
    """Callback function for hue trackbar"""
    global hue_value
    hue_value = val
    return None

def update_tolerance(val):
    """Callback function for tolerance trackbar"""
    global tolerance
    tolerance = val
    return None


def extract_color(image, hue, tol):
    """Extract pixels of a specific color based on HSV hue value"""
    # Convert to HSV color space
    hsv = cv2.cvtColor(image, cv2.COLOR_BGR2HSV)
    
    # Define range for the color
    lower_bound = np.array([max(0, hue - tol), 50, 50])
    upper_bound = np.array([min(179, hue + tol), 255, 255])
    
    # Create mask for the color
    mask = cv2.inRange(hsv, lower_bound, upper_bound)
    
    # Extract only the pixels of that color
    result = cv2.bitwise_and(image, image, mask=mask)
    
    return result, mask

# Read the original image
img = cv2.imread('ScreenShots\Factorio Start.png') 
# Display original image
img = cv2.resize(img,None, fx=0.5, fy=0.5)
cv2.imshow('Original', img)
# cv2.waitKey(0)

# Convert to graycsale
img_gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
# Blur the image for better edge detection
img_blur = cv2.GaussianBlur(img_gray, (3,3), 0) 
 
# Sobel Edge Detection
# sobelx = cv2.Sobel(src=img_blur, ddepth=cv2.CV_64F, dx=1, dy=0, ksize=5) # Sobel Edge Detection on the X axis
# sobely = cv2.Sobel(src=img_blur, ddepth=cv2.CV_64F, dx=0, dy=1, ksize=5) # Sobel Edge Detection on the Y axis
# sobelxy = cv2.Sobel(src=img_blur, ddepth=cv2.CV_64F, dx=1, dy=1, ksize=5) # Combined X and Y Sobel Edge Detection
# Display Sobel Edge Detection Images
# cv2.imshow('Sobel X Y using Sobel() function', sobelxy)
# cv2.waitKey(0)

hue_value = 10
tolerance = 0

cv2.namedWindow('Original', cv2.WINDOW_NORMAL)
cv2.namedWindow('Extracted Color', cv2.WINDOW_NORMAL)
cv2.namedWindow('Mask', cv2.WINDOW_NORMAL)

cv2.createTrackbar('Hue (0-179)', 'Extracted Color', 0, 179, update_hue)
cv2.createTrackbar('Tolerance', 'Extracted Color', 20, 50, update_tolerance)


while True:

    frame = img.copy()
    extracted, mask = extract_color(frame, hue_value, tolerance)


    cv2.imshow('Original', frame)
    cv2.imshow('Extracted Color', extracted)
    cv2.imshow('Mask', mask)

    if cv2.waitKey(30) & 0xFF == ord('q'):
        break
        # extracted, mask = cv2.extract_color(img, hue_value, tolerance)
# Canny Edge Detection
# edges = cv2.Canny(image=img_blur, threshold1=100, threshold2=200) # Canny Edge Detection
# Display Canny Edge Detection Image
# cv2.imshow('Canny Edge Detection', edges)
 
cv2.destroyAllWindows()