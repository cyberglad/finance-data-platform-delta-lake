from setuptools import setup, find_packages

setup(
    name="finance_platform",
    version="0.1.0",
    packages=find_packages(include=["src", "src.*", "pipelines", "pipelines.*"]),
    install_requires=[
        "pyspark>=3.5.0",
        "delta-spark>=3.1.0",
        "pydantic>=2.6.0",
        "PyYAML>=6.0",
    ],
    entry_points={
        "console_scripts": [
            "bronze_market_risk=pipelines.bronze.ingest_market_risk:main",
            "silver_market_risk=pipelines.silver.transform_market_risk:main",
            "gold_risk=pipelines.gold.aggregate_risk:main",
        ]
    },
)
