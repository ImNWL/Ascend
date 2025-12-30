import yfinance as yf
import pandas as pd
from datetime import datetime

stock_symbol = "TQQQ"

def calculate_ma(data, period):
    """计算简单移动平均线 (MA)"""
    return data.rolling(window=period).mean()

def calculate_rsi(data, period=14):
    """计算相对强弱指标 (RSI)"""
    delta = data.diff()
    gain = (delta.where(delta > 0, 0)).rolling(window=period).mean()
    loss = (-delta.where(delta < 0, 0)).rolling(window=period).mean()
    
    rs = gain / loss
    rsi = 100 - (100 / (1 + rs))
    return rsi

def analyze():
    start_year = 2021
    start_date = datetime(start_year - 1, 1, 1)
    end_date = datetime.now()
    
    print(f"正在获取{stock_symbol}从 {start_date.strftime('%Y-%m-%d')} 到 {end_date.strftime('%Y-%m-%d')} 的周线数据...\n")
    
    # 下载TQQQ周线数据
    stock = yf.Ticker(stock_symbol)
    df_unfiltered = stock.history(start=start_date, end=end_date, interval='1wk')
    
    if df_unfiltered.empty:
        print("未能获取到数据,请检查网络连接或日期范围")
        return
    
    # 计算MA 10周、20周、40周均线
    df_unfiltered['MA10'] = calculate_ma(df_unfiltered['Close'], 10)
    df_unfiltered['MA20'] = calculate_ma(df_unfiltered['Close'], 20)
    df_unfiltered['MA40'] = calculate_ma(df_unfiltered['Close'], 40)
    
    # 计算RSI(14周)
    df_unfiltered['RSI'] = calculate_rsi(df_unfiltered['Close'], 14)
    
    # 识别买入和卖出信号
    df_unfiltered['Signal'] = 0  # 0=持有, 1=买入信号, -1=卖出信号
    
    # 只处理start_year及之后的数据（使用copy避免SettingWithCopyWarning）
    df = df_unfiltered[df_unfiltered.index.year >= start_year].copy()
    
    for i in range(len(df)):
        curr_idx = df.index[i]
        
        curr_close = df.loc[curr_idx, 'Close']
        curr_ma10 = df.loc[curr_idx, 'MA10']
        curr_ma20 = df.loc[curr_idx, 'MA20']
        curr_ma40 = df.loc[curr_idx, 'MA40']
        curr_rsi = df.loc[curr_idx, 'RSI']

        # 买入信号: 价格高于MA10、MA20、MA40
        if curr_close > curr_ma10 and curr_close > curr_ma20 and curr_close > curr_ma40:
            df.loc[curr_idx, 'Signal'] = 1
        
        # 卖出信号: 价格低于MA40且RSI低于50
        elif curr_close < curr_ma40 and curr_rsi < 50:
            df.loc[curr_idx, 'Signal'] = -1
    
    # 回测交易
    initial_capital = 100  # 初始资金
    capital = initial_capital
    shares = 0  # 持有股数
    position = False  # 是否持仓
    trades = []  # 交易记录
    buy_price = 0  # 记录买入价格
    buy_capital = 0  # 记录买入时的资金
    
    for idx in df.index:
        signal = df.loc[idx, 'Signal']
        close_price = df.loc[idx, 'Close']
        rsi = df.loc[idx, 'RSI']
        
        # 买入信号
        if signal == 1 and not position:
            buy_capital = capital
            buy_price = close_price
            shares = capital / close_price
            position = True
            trades.append({
                'date': idx,
                'type': '买入',
                'price': close_price,
                'rsi': rsi,
                'profit_pct': 0
            })
            print(f"📈 {idx.strftime('%Y-%m-%d')} 价格高于三均线买入 - 价格: ${close_price:.2f}, 买入股数: {shares:.2f}, RSI: {rsi:.1f}")
        
        # 卖出信号
        elif signal == -1 and position:
            capital = shares * close_price
            profit_pct = ((capital - buy_capital) / buy_capital) * 100
            trades.append({
                'date': idx,
                'type': '卖出',
                'price': close_price,
                'rsi': rsi,
                'profit_pct': profit_pct
            })
            print(f"📉 {idx.strftime('%Y-%m-%d')} 价格低于MA40且RSI<50卖出 - 价格: ${close_price:.2f}, 卖出股数: {shares:.2f}, 资金: ${capital:.2f}, RSI: {rsi:.1f}, 本次收益: {profit_pct:+.2f}%")
            print()
            shares = 0
            position = False
    
    # 如果最后还持仓,按最后价格卖出
    if position:
        final_price = df.iloc[-1]['Close']
        final_rsi = df.iloc[-1]['RSI']
        capital = shares * final_price
        profit_pct = ((capital - buy_capital) / buy_capital) * 100
        trades.append({
            'date': df.index[-1],
            'type': '平仓',
            'price': final_price,
            'rsi': final_rsi,
            'profit_pct': profit_pct
        })
        print(f"💼 {df.index[-1].strftime('%Y-%m-%d')} 期末平仓 - 价格: ${final_price:.2f}, 资金: ${capital:.2f}, RSI: {final_rsi:.1f}, 本次收益: {profit_pct:+.2f}%")
    
    # 计算收益
    total_return = ((capital - initial_capital) / initial_capital) * 100
    
    # 计算买入持有策略收益作为对比
    buy_hold_shares = initial_capital / df.iloc[0]['Close']
    buy_hold_final = buy_hold_shares * df.iloc[-1]['Close']
    buy_hold_return = ((buy_hold_final - initial_capital) / initial_capital) * 100
    
    # 输出回测报告
    print("\n" + "=" * 60)
    print(f"      {stock_symbol} MA 10/20/40 + RSI 策略回测报告(周线)")
    print("=" * 60)
    
    print(f"\n📅 回测期间: {df.index[0].strftime('%Y-%m-%d')} 至 {df.index[-1].strftime('%Y-%m-%d')}")
    print(f"📊 共 {len(df)} 周")
    print(f"🔄 交易次数: {len(trades)} 次\n")
    
    print("-" * 60)
    print(f"💰 初始资金: ${initial_capital:,.2f}")
    print(f"💰 最终资金: ${capital:,.2f}")
    print(f"📈 策略总收益: {total_return:+.2f}%")
    
    print("-" * 60)
    print(f"📊 买入持有策略对比:")
    print(f"   初始价格: ${df.iloc[0]['Close']:.2f}")
    print(f"   最终价格: ${df.iloc[-1]['Close']:.2f}")
    print(f"   买入持有收益: {buy_hold_return:+.2f}%")
    
    print("-" * 60)
    print(f"🎯 策略表现: ", end="")
    if total_return > buy_hold_return:
        print(f"跑赢买入持有策略 {total_return - buy_hold_return:+.2f}%")
    else:
        print(f"跑输买入持有策略 {total_return - buy_hold_return:+.2f}%")
    
    print("=" * 60)
    
    # 输出详细交易记录
    if trades:
        print("\n📋 详细交易记录:")
        print("-" * 90)
        for i, trade in enumerate(trades, 1):
            if trade['type'] == '买入':
                print(f"{i}. {trade['date'].strftime('%Y-%m-%d')} | {trade['type']} | "
                      f"价格: ${trade['price']:.2f} | "
                      f"RSI: {trade['rsi']:.1f}")
            else:  # 卖出或平仓
                print(f"{i}. {trade['date'].strftime('%Y-%m-%d')} | {trade['type']} | "
                      f"价格: ${trade['price']:.2f} | "
                      f"RSI: {trade['rsi']:.1f} | "
                      f"本次收益: {trade['profit_pct']:+.2f}%")
        print("-" * 90)
    
    return df, trades

if __name__ == "__main__":
    analyze()

