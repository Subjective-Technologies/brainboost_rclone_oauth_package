from setuptools import setup, find_packages

with open("README.md", "r", encoding="utf-8") as fh:
    long_description = fh.read()

setup(
    name="brainboost_rclone_oauth_package",
    version="0.1.0",
    author="Subjective Technologies",
    author_email="pablo.borda@subjectivetechnologies.com",
    maintainer="Pablo Tomas Borda",
    maintainer_email="pablo.borda@subjectivetechnologies.com",
    description="OAuth helper flows for rclone-backed BrainBoost datasources.",
    long_description=long_description,
    long_description_content_type="text/markdown",
    url="https://github.com/Subjective-Technologies/brainboost_rclone_oauth_package",
    packages=find_packages(),
    classifiers=[
        "Programming Language :: Python :: 3",
        "Operating System :: OS Independent",
    ],
    python_requires=">=3.8",
    install_requires=[
        "requests>=2.0.0",
    ],
)
