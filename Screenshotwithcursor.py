import pyautogui
from PIL import Image, ImageDraw
import platform

def get_cursor_position():
    """Get the current cursor position."""
    return pyautogui.position()

def draw_cursor(image, x, y):
    """Draw a cursor arrow on the image at the specified position."""
    draw = ImageDraw.Draw(image)
    
    # Define cursor arrow points (simple arrow shape)
    cursor_points = [
        (x, y),           # tip
        (x, y + 16),      # bottom of shaft
        (x + 5, y + 12),  # inner corner
        (x + 9, y + 18),  # outer bottom
        (x + 11, y + 17), # outer middle
        (x + 7, y + 11),  # outer top
        (x + 12, y + 6),  # right point
    ]
    
    # Draw cursor with black outline and white fill
    draw.polygon(cursor_points, fill='white', outline='black')
    
    return image

def take_screenshot_with_cursor(filename=''):
    """
    Take a screenshot and add the cursor to it.
    
    Args:
        filename: Output filename for the screenshot (default: 'screenshot_with_cursor.png')
    """
    # Get cursor position before taking screenshot
    cursor_x, cursor_y = get_cursor_position()
    
    # Take screenshot
    screenshot = pyautogui.screenshot()
    
    # Add cursor to screenshot
    screenshot_with_cursor = draw_cursor(screenshot, cursor_x, cursor_y)
    
    return screenshot_with_cursor

if __name__ == "__main__":
    # Take screenshot with cursor
    take_screenshot_with_cursor()