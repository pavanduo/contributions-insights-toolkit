from setuptools import setup, find_packages

with open("README.md", "r", encoding="utf-8") as fh:
    long_description = fh.read()

with open("requirements.txt", "r", encoding="utf-8") as fh:
    requirements = [line.strip() for line in fh if line.strip() and not line.startswith("#")]

setup(
    name="contributions-insights-toolkit",
    version="1.0.0",
    author="Duolingo Engineers",
    author_email="engineering@duolingo.com",
    description="A comprehensive toolkit for analyzing engineering contributions - GitHub PRs, code reviews, Jira tickets, and generating actionable insights",
    long_description=long_description,
    long_description_content_type="text/markdown",
    url="https://github.com/duolingo/contributions-insights-toolkit",
    packages=find_packages(),
    classifiers=[
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3.9",
        "Programming Language :: Python :: 3.10",
        "Programming Language :: Python :: 3.11",
        "License :: OSI Approved :: Apache Software License",
        "Operating System :: OS Independent",
    ],
    python_requires=">=3.9",
    install_requires=requirements,
    entry_points={
        "console_scripts": [
            "contributions-insights=src.cli:main",
            "cit=src.cli:main",
            "toolkit=src.cli:main",
        ],
    },
    include_package_data=True,
    package_data={
        "": ["templates/*", "static/**/*", "config/*"],
    },
)

