# MCP PyAutoGUI Server

MCP (Model Context Protocol) server for PyAutoGUI and Tesseract OCR integration, allowing Cursor to control your PC.

## Features

- **Mouse Control**: Click, right-click, double-click, move, drag
- **Keyboard Control**: Type text, press keys, use hotkeys
- **Screen Capture**: Take screenshots, get pixel colors
- **OCR Integration**: Read text from screen or specific regions
- **Text Finding**: Locate text on screen and get its coordinates

## Prerequisites

- **Python 3.8+**
- **PyAutoGUI**
- **Tesseract OCR**
  - Windows: [Download Tesseract OCR](https://github.com/UB-Mannheim/tesseract/wiki)
  - macOS: `brew install tesseract`
  - Linux: `apt-get install tesseract-ocr`

## Installation

```bash
pip install mcp-pyautogui-server
```

## Configuration with Cursor

Add the MCP server to your Cursor configuration in `.cursor/mcp.json`:

```json
{
  "mcpServers": {
    "pyautogui": {
      "command": "mcp-pyautogui-server",
      "args": [""],
      "transport": "stdio"
    }
  }
}
```

## Available Tools

### Mouse Control

- **click(x, y)**: Left-click at coordinates (x, y)
- **right_click(x, y)**: Right-click at coordinates (x, y)
- **double_click(x, y)**: Double-click at coordinates (x, y)
- **move_to(x, y)**: Move cursor to coordinates (x, y)
- **drag_to(x, y, duration)**: Drag from current position to (x, y)
- **get_mouse_position()**: Get current mouse coordinates

### Keyboard Control

- **type_text(text)**: Type the specified text
- **press_key(key)**: Press a single key (e.g., 'enter', 'tab', 'a')
- **hotkey(keys)**: Press multiple keys together (e.g., 'ctrl c')

### Screen Control

- **take_screenshot(filename)**: Save a screenshot to the specified file
- **get_screen_size()**: Get screen resolution
- **scroll(amount)**: Scroll up (positive) or down (negative)
- **pixel_color(x, y)**: Get RGB color of pixel at (x, y)

### OCR Functions

- **ocr_screen()**: Perform OCR on the entire screen
- **ocr_region(x, y, width, height)**: Perform OCR on a specific region
- **find_text_on_screen(text)**: Find text on screen and return coordinates

## Usage in Cursor

With the server configured, you can use it in Cursor by asking it to perform actions:

- "Click at position (500, 300)"
- "Type 'Hello, world!'"
- "Press Ctrl+C to copy selected text"
- "Find the text 'Submit' on the screen and click it"
- "Take a screenshot of the screen"
- "Read the text in the top-right corner of the screen"

## For Accessibility Users

This tool is especially useful for users with mobility impairments who can use Cursor's voice or eye-tracking interfaces to control their PC.

## License

MIT License 