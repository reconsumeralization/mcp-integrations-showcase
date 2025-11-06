"""
Setup script for the MCP PyAutoGUI Server package
"""

from setuptools import setup, find_packages

setup(
    name="mcp-pyautogui-server",
    version="0.1.0",
    description="MCP server for PyAutoGUI and Tesseract OCR integration",
    author="MCP PyAutoGUI Contributors",
    packages=find_packages(),
    install_requires=[
        "pyautogui>=0.9.54",
        "pytesseract>=0.3.10",
        "pillow>=9.0.0",
        "mcp>=1.6.0",
    ],
    entry_points={
        "console_scripts": [
            "mcp-pyautogui-server=mcp_pyautogui_server.server:main",
        ],
    },
    classifiers=[
        "Development Status :: 3 - Alpha",
        "Intended Audience :: Developers",
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3.8",
        "Programming Language :: Python :: 3.9",
        "Programming Language :: Python :: 3.10",
        "Programming Language :: Python :: 3.11",
    ],
    python_requires=">=3.8",
) 