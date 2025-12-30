"""数据模型"""
from pydantic import BaseModel
from typing import List, Optional


class StockDataPoint(BaseModel):
    date: str
    open: float
    high: float
    low: float
    close: float
    volume: int
    sma_10: Optional[float] = None
    sma_20: Optional[float] = None
    sma_40: Optional[float] = None
    rsi: Optional[float] = None


class StockDataResponse(BaseModel):
    stock_code: str
    stock_name: str
    period: str
    interval: str
    data: List[StockDataPoint]
    total_records: int

