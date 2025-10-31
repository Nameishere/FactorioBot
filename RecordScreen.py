import cv2
import numpy as np
import pyautogui

def mainRECORDER():

    width, height = pyautogui.size()
    codec = cv2.VideoWriter_fourcc(*'XVID')
    fps = 15.0
    out = cv2.VideoWriter('output.avi', codec, fps, (width, height))


    # Create an Empty window
    cv2.namedWindow("Live", cv2.WINDOW_NORMAL)

    # Resize this window
    cv2.resizeWindow("Live", 480, 270)

    while True:

        # Take screenshot using PyAutoGUI
        img = pyautogui.screenshot()

        # Convert the screenshot to a numpy array
        frame = np.array(img)

        # Convert it from BGR(Blue, Green, Red) to
        # RGB(Red, Green, Blue)
        frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)

        # Write it to the output file
        out.write(frame)
        
        # Optional: Display the recording screen
        cv2.imshow('Live', frame)
        
        # Stop recording when we press 'q'
        if cv2.waitKey(1) == ord('q'):
            break

        if cv2.getWindowProperty('Live', cv2.WND_PROP_VISIBLE) < 1:
            break

    out.release()

    cv2.destroyAllWindows()


    # Release the Video writer

mainRECORDER()