#!/usr/bin/env python3
"""
MCP Server for PyAutoGUI and Tesseract OCR

This script creates an MCP server with stdio transport that exposes
PyAutoGUI and Tesseract OCR functionality as tools for use by Cursor.
"""

import os
import json
import logging
import sys
import time
import platform
from typing import Dict, Any, List, Tuple, Optional
from pathlib import Path

# Import MCP SDK
from mcp.server import Server
from mcp.stdio_server import serve_stdio
from mcp.tools import Tool, Parameter

# Import PyAutoGUI for screen control
import pyautogui
# Disable fail-safe to prevent cursor stop
pyautogui.FAILSAFE = False

# Import Tesseract OCR and PIL for screen text recognition
import pytesseract
from PIL import Image, ImageGrab

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    filename="mcp_pyautogui_server.log"  # Log to file instead of stdout for stdio transport
)
logger = logging.getLogger("MCPPyAutoGUIServer")

def main():
    # Initialize MCP server for stdio
    server = Server()

    # Define tools for PyAutoGUI

    @server.tool("click")
    @Parameter("x", description="X coordinate to click", type="integer")
    @Parameter("y", description="Y coordinate to click", type="integer")
    def tool_click(x: int, y: int) -> Dict[str, Any]:
        """Click at the specified coordinates (x, y)."""
        try:
            pyautogui.click(x=x, y=y)
            return {"success": True}
        except Exception as e:
            logger.error(f"Error clicking at ({x}, {y}): {e}")
            return {"success": False, "error": str(e)}

    @server.tool("right_click")
    @Parameter("x", description="X coordinate to right-click", type="integer")
    @Parameter("y", description="Y coordinate to right-click", type="integer")
    def tool_right_click(x: int, y: int) -> Dict[str, Any]:
        """Right-click at the specified coordinates (x, y)."""
        try:
            pyautogui.rightClick(x=x, y=y)
            return {"success": True}
        except Exception as e:
            logger.error(f"Error right-clicking at ({x}, {y}): {e}")
            return {"success": False, "error": str(e)}

    @server.tool("double_click")
    @Parameter("x", description="X coordinate to double-click", type="integer")
    @Parameter("y", description="Y coordinate to double-click", type="integer")
    def tool_double_click(x: int, y: int) -> Dict[str, Any]:
        """Double-click at the specified coordinates (x, y)."""
        try:
            pyautogui.doubleClick(x=x, y=y)
            return {"success": True}
        except Exception as e:
            logger.error(f"Error double-clicking at ({x}, {y}): {e}")
            return {"success": False, "error": str(e)}

    @server.tool("move_to")
    @Parameter("x", description="X coordinate to move to", type="integer")
    @Parameter("y", description="Y coordinate to move to", type="integer")
    def tool_move_to(x: int, y: int) -> Dict[str, Any]:
        """Move the cursor to the specified coordinates (x, y)."""
        try:
            pyautogui.moveTo(x=x, y=y, duration=0.5)
            return {"success": True}
        except Exception as e:
            logger.error(f"Error moving to ({x}, {y}): {e}")
            return {"success": False, "error": str(e)}

    @server.tool("drag_to")
    @Parameter("x", description="X coordinate to drag to", type="integer")
    @Parameter("y", description="Y coordinate to drag to", type="integer")
    @Parameter("duration", description="Duration of drag in seconds", type="number", default=1.0)
    def tool_drag_to(x: int, y: int, duration: float = 1.0) -> Dict[str, Any]:
        """Drag from current position to specified coordinates (x, y)."""
        try:
            pyautogui.dragTo(x=x, y=y, duration=duration)
            return {"success": True}
        except Exception as e:
            logger.error(f"Error dragging to ({x}, {y}): {e}")
            return {"success": False, "error": str(e)}

    @server.tool("type_text")
    @Parameter("text", description="Text to type", type="string")
    def tool_type_text(text: str) -> Dict[str, Any]:
        """Type the specified text."""
        try:
            pyautogui.write(text)
            return {"success": True}
        except Exception as e:
            logger.error(f"Error typing text: {e}")
            return {"success": False, "error": str(e)}

    @server.tool("press_key")
    @Parameter("key", description="Key to press (e.g., 'enter', 'tab', 'a')", type="string")
    def tool_press_key(key: str) -> Dict[str, Any]:
        """Press a single key."""
        try:
            pyautogui.press(key)
            return {"success": True}
        except Exception as e:
            logger.error(f"Error pressing key {key}: {e}")
            return {"success": False, "error": str(e)}

    @server.tool("hotkey")
    @Parameter("keys", description="Space-separated keys for hotkey combination (e.g., 'ctrl c')", type="string")
    def tool_hotkey(keys: str) -> Dict[str, Any]:
        """Press a combination of keys simultaneously (hotkey)."""
        try:
            key_list = keys.split()
            pyautogui.hotkey(*key_list)
            return {"success": True}
        except Exception as e:
            logger.error(f"Error using hotkey {keys}: {e}")
            return {"success": False, "error": str(e)}

    @server.tool("scroll")
    @Parameter("amount", description="Amount to scroll (positive for up, negative for down)", type="integer")
    def tool_scroll(amount: int) -> Dict[str, Any]:
        """Scroll up or down."""
        try:
            pyautogui.scroll(amount)
            return {"success": True}
        except Exception as e:
            logger.error(f"Error scrolling {amount}: {e}")
            return {"success": False, "error": str(e)}

    @server.tool("take_screenshot")
    @Parameter("filename", description="Filename to save the screenshot to", type="string")
    def tool_take_screenshot(filename: str) -> Dict[str, Any]:
        """Take a screenshot and save it to the specified file."""
        try:
            screenshot = pyautogui.screenshot()
            screenshot.save(filename)
            return {"success": True, "path": str(Path(filename).absolute())}
        except Exception as e:
            logger.error(f"Error taking screenshot: {e}")
            return {"success": False, "error": str(e)}

    @server.tool("get_mouse_position")
    def tool_get_mouse_position() -> Dict[str, Any]:
        """Get the current mouse cursor position."""
        try:
            x, y = pyautogui.position()
            return {"x": x, "y": y}
        except Exception as e:
            logger.error(f"Error getting mouse position: {e}")
            return {"success": False, "error": str(e)}

    @server.tool("get_screen_size")
    def tool_get_screen_size() -> Dict[str, Any]:
        """Get the screen size."""
        try:
            width, height = pyautogui.size()
            return {"width": width, "height": height}
        except Exception as e:
            logger.error(f"Error getting screen size: {e}")
            return {"success": False, "error": str(e)}

    @server.tool("get_os")
    def tool_get_os() -> Dict[str, Any]:
        """Get the operating system name."""
        try:
            return {"os": platform.system()}
        except Exception as e:
            logger.error(f"Error getting OS: {e}")
            return {"success": False, "error": str(e)}

    @server.tool("pixel_color")
    @Parameter("x", description="X coordinate", type="integer")
    @Parameter("y", description="Y coordinate", type="integer")
    def tool_pixel_color(x: int, y: int) -> Dict[str, Any]:
        """Get the color of the pixel at the specified coordinates."""
        try:
            pixel = pyautogui.pixel(x, y)
            return {"r": pixel[0], "g": pixel[1], "b": pixel[2], "rgb": pixel}
        except Exception as e:
            logger.error(f"Error getting pixel color at ({x}, {y}): {e}")
            return {"success": False, "error": str(e)}

    # Tools for Tesseract OCR

    @server.tool("ocr_screen")
    def tool_ocr_screen() -> Dict[str, Any]:
        """Perform OCR on the entire screen."""
        try:
            screenshot = pyautogui.screenshot()
            text = pytesseract.image_to_string(screenshot)
            return {"text": text}
        except Exception as e:
            logger.error(f"Error performing OCR on screen: {e}")
            return {"success": False, "error": str(e)}

    @server.tool("ocr_region")
    @Parameter("x", description="X coordinate of top-left corner", type="integer")
    @Parameter("y", description="Y coordinate of top-left corner", type="integer")
    @Parameter("width", description="Width of region", type="integer")
    @Parameter("height", description="Height of region", type="integer")
    def tool_ocr_region(x: int, y: int, width: int, height: int) -> Dict[str, Any]:
        """Perform OCR on a specific region of the screen."""
        try:
            region = (x, y, x + width, y + height)
            screenshot = ImageGrab.grab(bbox=region)
            text = pytesseract.image_to_string(screenshot)
            return {"text": text}
        except Exception as e:
            logger.error(f"Error performing OCR on region ({x}, {y}, {width}, {height}): {e}")
            return {"success": False, "error": str(e)}

    @server.tool("find_text_on_screen") 
    @Parameter("text", description="Text to find on screen", type="string")
    def tool_find_text_on_screen(text: str) -> Dict[str, Any]:
        """Find text on screen and return coordinates."""
        try:
            # Take a screenshot
            screenshot = pyautogui.screenshot()
            
            # Convert the screenshot to grayscale for OCR
            img_data = pytesseract.image_to_data(screenshot, output_type=pytesseract.Output.DICT)
            
            found_positions = []
            for i, word in enumerate(img_data['text']):
                if text.lower() in word.lower():
                    # Get the bounding box of the text
                    x = img_data['left'][i]
                    y = img_data['top'][i]
                    width = img_data['width'][i]
                    height = img_data['height'][i]
                    
                    # Calculate center of text
                    center_x = x + width // 2
                    center_y = y + height // 2
                    
                    found_positions.append({
                        "x": center_x,
                        "y": center_y,
                        "text": word
                    })
            
            if found_positions:
                return {"success": True, "positions": found_positions}
            else:
                return {"success": False, "message": f"Text '{text}' not found on screen"}
                
        except Exception as e:
            logger.error(f"Error finding text on screen: {e}")
            return {"success": False, "error": str(e)}

    # Start the server using stdio
    logger.info("Starting MCP PyAutoGUI server with stdio transport")
    serve_stdio(server)

if __name__ == "__main__":
    main() 