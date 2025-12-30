"""
2025年价格分析程序
"""

import yfinance as yf

stock_symbol = "BTC-USD"

def analyze():
    # 下载QQQ 2025年的数据
    stock = yf.Ticker(stock_symbol)
    
    # 获取2025年的历史数据
    start_date = "2025-01-01"
    end_date = "2025-12-24"
    
    print(f"正在获取{stock_symbol}从 {start_date} 到 {end_date} 的数据...\n")
    
    df = stock.history(start=start_date, end=end_date)
    
    if df.empty:
        print("未能获取到数据，请检查网络连接或日期范围")
        return
    
    # 获取2024年最后一个交易日的收盘价作为开年基准价格
    df_prev_year = stock.history(start="2024-12-01", end="2024-12-31")
    if df_prev_year.empty:
        print("未能获取到2024年数据")
        return
    opening_price = df_prev_year.iloc[-1]['Close']
    prev_year_last_date = df_prev_year.index[-1]
    
    # 第一个交易日
    first_trading_day = df.index[0]
    
    # 2. 年内最高价格 (YTD High)
    ytd_high = df['High'].max()
    ytd_high_date = df['High'].idxmax()
    # 计算最高价时的YTD涨跌幅
    ytd_high_change = ((ytd_high - opening_price) / opening_price) * 100
    
    # 3. 年内最低价格 (YTD Low)
    ytd_low = df['Low'].min()
    ytd_low_date = df['Low'].idxmin()
    # 计算最低价时的YTD涨跌幅
    ytd_low_change = ((ytd_low - opening_price) / opening_price) * 100
    
    # 4. 最新收盘价
    latest_date = df.index[-1]
    latest_close = df.iloc[-1]['Close']
    
    # 输出结果
    print("=" * 50)
    print(f"        {stock_symbol} 2025年价格分析报告")
    print("=" * 50)
    
    print(f"\n📅 数据范围: {first_trading_day.strftime('%Y-%m-%d')} 至 {latest_date.strftime('%Y-%m-%d')}")
    print(f"📊 共 {len(df)} 个交易日\n")
    
    print("-" * 50)
    print(f"🎯 开年基准价格 (2024年最后收盘价):")
    print(f"   日期: {prev_year_last_date.strftime('%Y-%m-%d')}")
    print(f"   价格: ${opening_price:.2f}")
    
    print("-" * 50)
    print(f"📈 年内最高价 (YTD High):")
    print(f"   日期: {ytd_high_date.strftime('%Y-%m-%d')}")
    print(f"   价格: ${ytd_high:.2f}")
    print(f"   YTD涨幅: {ytd_high_change:+.2f}%")
    
    print("-" * 50)
    print(f"📉 年内最低价 (YTD Low):")
    print(f"   日期: {ytd_low_date.strftime('%Y-%m-%d')}")
    print(f"   价格: ${ytd_low:.2f}")
    print(f"   YTD跌幅: {ytd_low_change:+.2f}%")
    
    print("-" * 50)
    print(f"💰 最新收盘价:")
    print(f"   日期: {latest_date.strftime('%Y-%m-%d')}")
    print(f"   价格: ${latest_close:.2f}")
    
    print("-" * 50)
    # 计算涨跌幅
    ytd_change = ((latest_close - opening_price) / opening_price) * 100
    print(f"📊 当前YTD涨跌幅: {ytd_change:+.2f}%")
    print("=" * 50)
    
    return df

if __name__ == "__main__":
    analyze()
