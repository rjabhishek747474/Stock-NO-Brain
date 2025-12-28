from setuptools import setup, find_packages

setup(
    name="stockmarket-common",
    version="1.0.0",
    description="Shared library for StockMarket-No-Brain microservices",
    author="StockMarket Team",
    packages=find_packages(),
    python_requires=">=3.11",
    install_requires=[
        "pydantic>=2.0.0",
        "pydantic-settings>=2.0.0",
        "PyJWT>=2.8.0",
        "redis>=5.0.0",
        "fastapi>=0.104.0",
    ],
    extras_require={
        "dev": [
            "pytest>=7.0.0",
            "pytest-asyncio>=0.21.0",
        ],
    },
)
