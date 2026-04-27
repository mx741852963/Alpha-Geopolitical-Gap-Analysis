"""Information about the Russian-Ukrainian war and the stocks.

This information is received by some interface functions
and return stock withdrawal functions.
Do not modify the stock names unless you are aware of them. Thank you
"""

APP_STATIC_INFO = """
Alpha: Geopolitical Gap Analysis Tool
Why this analysis matters?
The Shockwave: On February 24, 2022, the markets didn't just move; they fractured.
Energy vs Tech: While tech stocks plummeted,energy & commodities reached historic peaks.
The Mission: Alpha measures the 'scar tissue' left by global conflicts allowing analysts
to quantify price fractures and assess market resilience in the face of crisis.
"""

PLOTS_DATA = [
    {
        "id": "plot_1",
        "title": "The Panic Volume:\nOur Volume-Price chart identifies\
the exact days of extreme market conviction or panic selling.",
    },
    {
        "id": "plot_2",
        "title": "The War Gap:\nMeasures the median price fracture\
before and after the conflict to quantify the net value impact.",
    },
    {
        "id": "plot_3",
        "title": "Volatility Footprint:\nA daily return histogram that\
visualizes how the conflict expanded the asset's risk profile.",
    },
    {
        "id": "plot_4",
        "title": "Forced Correlation:\nA scatter plot revealing how\
the war forced unrelated assets to move in synchronized patterns.",
    },
    {
        "id": "plot_5",
        "title": "Structural Stability:\nBox plot comparison showing the\
range of price outliers and market uncertainty post-invasion.",
    },
    {
        "id": "plot_6",
        "title": "Market Heatmap:\nA strategic overview identifying\
which sectors acted as Safe Havens and which were High-Sensitivity.",
    },
]
symbols_list = [
    "LMT",
    "RTX",
    "NOC",
    "GD",
    "BA",
    "CL=F",
    "BZ=F",
    "NG=F",
    "XOM",
    "CVX",
    "AMD",
    "GC=F",
    "CC=F",
    "GOOGL",
    "SLV",
    "DX-Y.NYB",
    "CHFUSD=X",
    "PLTR",
    "CRWD",
    "PANW",
    "ZW=F",
    "ZC=F",
    "ADM",
    "BG",
    "^VIX",
    "^GSPC",
]
