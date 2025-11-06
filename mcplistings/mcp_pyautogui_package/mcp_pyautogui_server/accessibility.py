"""
Accessibility Tools for MCP PyAutoGUI Server

This module provides specialized tools to enhance accessibility for users
with disabilities, particularly focusing on eye-tracking and voice control
scenarios.
"""

import logging
import pyautogui
import pytesseract
from typing import Dict, Any, List, Tuple, Optional

logger = logging.getLogger("MCPPyAutoGUIAccessibility")

def click_on_text(text: str) -> Dict[str, Any]:
    """Find text on screen and click on it - shortcut for find + click."""
    try:
        # Take a screenshot
        screenshot = pyautogui.screenshot()
        
        # Convert the screenshot for OCR
        img_data = pytesseract.image_to_data(screenshot, output_type=pytesseract.Output.DICT)
        
        for i, word in enumerate(img_data['text']):
            if text.lower() in word.lower():
                # Get the bounding box and center
                x = img_data['left'][i]
                y = img_data['top'][i]
                width = img_data['width'][i]
                height = img_data['height'][i]
                
                # Calculate center of text
                center_x = x + width // 2
                center_y = y + height // 2
                
                # Click at center
                pyautogui.click(center_x, center_y)
                return {
                    "success": True, 
                    "clicked_at": (center_x, center_y),
                    "text_found": word
                }
        
        return {"success": False, "message": f"Text '{text}' not found on screen"}
            
    except Exception as e:
        logger.error(f"Error clicking on text: {e}")
        return {"success": False, "error": str(e)}

def grid_click(grid_size: int = 3) -> Dict[str, Any]:
    """
    Create a grid system for easier targeting.
    Returns the coordinates for each cell of the grid.
    """
    try:
        # Get screen size
        width, height = pyautogui.size()
        
        # Calculate cell size
        cell_width = width // grid_size
        cell_height = height // grid_size
        
        # Create grid
        grid = []
        for row in range(grid_size):
            grid_row = []
            for col in range(grid_size):
                center_x = (col * cell_width) + (cell_width // 2)
                center_y = (row * cell_height) + (cell_height // 2)
                grid_row.append({
                    "cell": f"{row+1}x{col+1}",
                    "center": (center_x, center_y)
                })
            grid.append(grid_row)
        
        return {"success": True, "grid": grid, "grid_size": grid_size}
                
    except Exception as e:
        logger.error(f"Error creating grid: {e}")
        return {"success": False, "error": str(e)}

def click_grid_cell(row: int, col: int, grid_size: int = 3) -> Dict[str, Any]:
    """Click at the center of the specified grid cell."""
    try:
        # Get screen size
        width, height = pyautogui.size()
        
        # Validate row and column
        if row < 1 or row > grid_size or col < 1 or col > grid_size:
            return {
                "success": False, 
                "message": f"Invalid cell: row {row}, col {col}. Grid size is {grid_size}x{grid_size}"
            }
        
        # Calculate cell size
        cell_width = width // grid_size
        cell_height = height // grid_size
        
        # Calculate center of the specified cell
        center_x = ((col-1) * cell_width) + (cell_width // 2)
        center_y = ((row-1) * cell_height) + (cell_height // 2)
        
        # Click at center
        pyautogui.click(center_x, center_y)
        
        return {
            "success": True, 
            "clicked_at": (center_x, center_y),
            "cell": f"{row}x{col}"
        }
                
    except Exception as e:
        logger.error(f"Error clicking grid cell: {e}")
        return {"success": False, "error": str(e)}

def magnify_area(x: int, y: int, zoom_factor: float = 2.0) -> Dict[str, Any]:
    """
    Simulate magnification of an area.
    Returns coordinates that would be used for a magnification tool.
    """
    try:
        # Get screen size
        width, height = pyautogui.size()
        
        # Calculate the region to magnify
        region_width = width // zoom_factor
        region_height = height // zoom_factor
        
        # Calculate the top-left corner of the region
        left = max(0, x - (region_width // 2))
        top = max(0, y - (region_height // 2))
        
        # Ensure the region stays within the screen
        if left + region_width > width:
            left = width - region_width
        if top + region_height > height:
            top = height - region_height
        
        # This is a simulation of what would be magnified
        region = {
            "left": int(left),
            "top": int(top),
            "width": int(region_width),
            "height": int(region_height),
            "zoom_factor": zoom_factor
        }
        
        # Move to the center of the specified point for reference
        pyautogui.moveTo(x, y, duration=0.2)
        
        return {"success": True, "magnification_region": region}
        
    except Exception as e:
        logger.error(f"Error magnifying area: {e}")
        return {"success": False, "error": str(e)}

def start_eye_control_simulation(dwell_time: float = 1.0) -> Dict[str, Any]:
    """
    Simulate eye-control by adding dwell time before clicking.
    This is a placeholder for actual eye-tracking integration.
    """
    try:
        return {
            "success": True,
            "message": f"Eye control simulation activated with dwell time of {dwell_time} seconds",
            "dwell_time": dwell_time
        }
    except Exception as e:
        logger.error(f"Error starting eye control simulation: {e}")
        return {"success": False, "error": str(e)}

def click_with_dwell(x: int, y: int, dwell_time: float = 1.0) -> Dict[str, Any]:
    """Click after dwelling at a position for the specified time."""
    try:
        # Move to the position
        pyautogui.moveTo(x, y, duration=0.2)
        
        # Wait for dwell time
        pyautogui.sleep(dwell_time)
        
        # Click
        pyautogui.click(x, y)
        
        return {
            "success": True,
            "clicked_at": (x, y),
            "dwell_time": dwell_time
        }
    except Exception as e:
        logger.error(f"Error clicking with dwell: {e}")
        return {"success": False, "error": str(e)} 