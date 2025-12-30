"""FastAPI主程序"""
from fastapi import FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from loguru import logger
import sys
import pandas as pd

from config import DEFAULT_PERIOD, DEFAULT_INTERVAL
from models import StockDataPoint, StockDataResponse
from data_fetcher import fetch_stock_data
from indicators import calculate_indicators


# 日志配置
logger.remove()
logger.add(sys.stdout, level="INFO")

# FastAPI应用
app = FastAPI(title="Ascend Stock Analysis API", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/")
async def root():
    return {"status": "ok", "docs": "/docs"}


@app.get("/api/stocks/{stock_code}", response_model=StockDataResponse)
async def get_stock_data(
    stock_code: str,
    period: str = Query(default=DEFAULT_PERIOD),
    interval: str = Query(default=DEFAULT_INTERVAL)
):
    """获取股票数据及技术指标"""
    try:
        # 获取数据
        df, stock_name = fetch_stock_data(stock_code, period, interval)
        
        # 计算指标
        df = calculate_indicators(df)
        
        # 转换响应
        data_points = [
            StockDataPoint(
                date=date.strftime('%Y-%m-%d'),
                open=round(row['open'], 2),
                high=round(row['high'], 2),
                low=round(row['low'], 2),
                close=round(row['close'], 2),
                volume=int(row['volume']),
                sma_10=round(row['sma_10'], 2) if pd.notna(row['sma_10']) else None,
                sma_20=round(row['sma_20'], 2) if pd.notna(row['sma_20']) else None,
                sma_40=round(row['sma_40'], 2) if pd.notna(row['sma_40']) else None,
                rsi=round(row['rsi'], 2) if pd.notna(row['rsi']) else None,
            )
            for date, row in df.iterrows()
        ]
        
        return StockDataResponse(
            stock_code=stock_code,
            stock_name=stock_name,
            period=period,
            interval=interval,
            data=data_points,
            total_records=len(data_points)
        )
        
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        logger.error(f"错误: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=str(e))


if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)

