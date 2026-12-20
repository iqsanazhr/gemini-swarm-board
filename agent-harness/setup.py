from setuptools import find_namespace_packages, setup

setup(
    name="cli-anything-gemini-desktop",
    version="0.1.0",
    description="Agent-native Windows UIA CLI harness for Google Gemini Desktop",
    packages=find_namespace_packages(include=["cli_anything.*"]),
    python_requires=">=3.10",
    install_requires=[
        "click>=8.0",
        "prompt-toolkit>=3.0",
        "uiautomation>=2.0",
    ],
    entry_points={
        "console_scripts": [
            "cli-anything-gemini-desktop=cli_anything.gemini_desktop.gemini_desktop_cli:main",
            "gemini-desktop=cli_anything.gemini_desktop.gemini_desktop_cli:main",
        ],
    },
    package_data={
        "cli_anything.gemini_desktop": ["skills/*.md"],
    },
    include_package_data=True,
)
