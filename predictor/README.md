# CSI 300 Index Prediction Model

A simple dual moving average model for predicting CSI 300 Index.

## Features
- Uses 5-day and 20-day moving averages
- Predicts next 7 days based on past 1 year data
- Generates trading signals (Bullish/Bearish)
- Visualizes results with charts

## Installation

```bash
pip install -r requirements.txt
```

## Usage

```bash
python predict_hs300.py
```

## Output
- Console: Prediction summary with statistics
- Chart: `hs300_prediction.png` with price trends and signals

