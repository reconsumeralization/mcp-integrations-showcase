"""
Setup script for the MCPTools package
"""

from setuptools import setup, find_packages

setup(
    name="mcptools",
    version="0.1.0",
    description="Tools for scraping, analyzing, and creating MCP tools for Cursor",
    author="MCPTools Contributors",
    packages=find_packages(),
    install_requires=[
        "requests>=2.31.0",
        "beautifulsoup4>=4.12.2",
    ],
    entry_points={
        "console_scripts": [
            "mcptools=mcptools.__main__:main",
            "mcptools-pipeline=mcptools.cli:main",
        ],
    },
    classifiers=[
        "Development Status :: 3 - Alpha",
        "Intended Audience :: Developers",
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3.7",
        "Programming Language :: Python :: 3.8",
        "Programming Language :: Python :: 3.9",
        "Programming Language :: Python :: 3.10",
        "Programming Language :: Python :: 3.11",
    ],
    python_requires=">=3.7",
) 