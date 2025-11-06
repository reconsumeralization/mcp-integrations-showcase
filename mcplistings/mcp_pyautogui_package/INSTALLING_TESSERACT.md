# Installing Tesseract OCR

Tesseract OCR is required for the text recognition functionality in the MCP PyAutoGUI Server. Here's how to install it on different platforms:

## Windows

1. Download the Tesseract installer from the [UB Mannheim GitHub repository](https://github.com/UB-Mannheim/tesseract/wiki)
2. Run the installer and choose **"Add to PATH"** during installation
3. Verify the installation by opening Command Prompt and running:
   ```
   tesseract --version
   ```

## macOS

1. Install using Homebrew:
   ```
   brew install tesseract
   ```
2. Verify the installation:
   ```
   tesseract --version
   ```

## Linux (Ubuntu/Debian)

1. Install using apt:
   ```
   sudo apt update
   sudo apt install tesseract-ocr
   ```
2. Verify the installation:
   ```
   tesseract --version
   ```

## Configuring the Path

If Tesseract is installed but not found by pytesseract, you can specify the path in your Python code:

```python
import pytesseract

# Windows example
pytesseract.pytesseract.tesseract_cmd = r'C:\Program Files\Tesseract-OCR\tesseract.exe'

# macOS/Linux example (usually not needed if in PATH)
# pytesseract.pytesseract.tesseract_cmd = r'/usr/local/bin/tesseract'
```

## Language Support

By default, Tesseract includes English language support. For additional languages:

- **Windows**: Download language data files from the installer
- **macOS**: `brew install tesseract-lang`
- **Linux**: `sudo apt install tesseract-ocr-all` or specific language packages

## Troubleshooting

If you encounter errors with Tesseract:

1. Make sure Tesseract is properly installed and in your PATH
2. Try specifying the full path to the executable as shown above
3. Check that you have read/write permissions to the directories where you're saving screenshots
4. For Windows, ensure you have the Visual C++ Redistributable installed

## Integration with MCP PyAutoGUI Server

The MCP PyAutoGUI Server is configured to use the system-installed Tesseract. If Tesseract is not found, OCR-related tools will return error messages but other functionality will still work. 