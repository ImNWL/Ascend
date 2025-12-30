"""技术指标计算"""
import pandas as pd
from config import SMA_PERIODS, RSI_PERIOD


def calculate_indicators(df: pd.DataFrame) -> pd.DataFrame:
    """计算SMA和RSI"""
    df = df.copy()
    
    # SMA
    for period in SMA_PERIODS:
        df[f'sma_{period}'] = df['close'].rolling(window=period).mean()
    
    # RSI
    delta = df['close'].diff()
    gain = delta.clip(lower=0)
    loss = -delta.clip(upper=0)
    avg_gain = gain.ewm(com=RSI_PERIOD - 1, min_periods=RSI_PERIOD, adjust=False).mean()
    avg_loss = loss.ewm(com=RSI_PERIOD - 1, min_periods=RSI_PERIOD, adjust=False).mean()
    rs = avg_gain / avg_loss
    df['rsi'] = 100 - (100 / (1 + rs))
    
    return df

