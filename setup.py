"""Setup para o projeto de impressão 3D."""

from setuptools import setup, find_packages

with open("README.md", "r", encoding="utf-8") as fh:
    long_description = fh.read()

setup(
    name="impressao-3d",
    version="1.0.0",
    author="Paulo Sergio",
    description="Sistema completo de impressão 3D em Python",
    long_description=long_description,
    long_description_content_type="text/markdown",
    packages=find_packages(),
    classifiers=[
        "Programming Language :: Python :: 3",
        "License :: OSI Approved :: MIT License",
        "Operating System :: OS Independent",
        "Development Status :: 4 - Beta",
        "Intended Audience :: Developers",
        "Topic :: Multimedia :: Graphics :: 3D Modeling",
    ],
    python_requires=">=3.8",
    install_requires=[
        "numpy>=1.21.0",
        "trimesh>=3.15.0",
        "pillow>=9.0.0",
        "cadquery>=2.3.0",
        "scipy>=1.7.0",
        "click>=8.0.0",
        "matplotlib>=3.5.0",
    ],
    entry_points={
        "console_scripts": [
            "impressao3d=interface.cli:cli",
        ],
    },
)

