"""数据获取"""
import yfinance as yf
import pandas as pd
from typing import Tuple
from datetime import datetime
from loguru import logger


def fetch_stock_data(stock_code: str, period: str, interval: str) -> Tuple[pd.DataFrame, str]:
    """获取股票数据"""
    # 规范化代码
    code = stock_code.strip().upper()
    if code.isdigit() and len(code) == 6:
        code = f"{code}.SS" if code.startswith('6') else f"{code}.SZ"
    
    logger.info(f"获取: {code}, start=2015-01-01, interval={interval}")
    
    ticker = yf.Ticker(code)
    # 使用start参数从2015年1月1日开始获取
    df = ticker.history(start="2015-01-01", interval=interval, auto_adjust=True)
    
    if df.empty:
        raise ValueError(f"未找到股票 {code}")
    
    try:
        stock_name = ticker.info.get('longName') or ticker.info.get('shortName') or code
    except:
        stock_name = code
    
    # 清洗数据
    df.columns = df.columns.str.lower()
    df = df[['open', 'high', 'low', 'close', 'volume']].dropna().sort_index()
    
    logger.info(f"成功: {len(df)} 条 (从 {df.index[0].date()} 到 {df.index[-1].date()})")
    return df, stock_name

