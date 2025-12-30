"""
TQQQ EMA 5/30 金叉死叉策略回测程序
策略说明:
- 金叉(EMA5上穿EMA30)时买入
- 死叉(EMA5下穿EMA30)时卖出
- 以收盘价为准进行交易
"""

import yfinance as yf
import pandas as pd
from datetime import datetime, timedelta

stock_symbol = "TQQQ"

def calculate_ema(data, period):
    """计算指数移动平均线 (EMA)"""
    return data.ewm(span=period, adjust=False).mean()

def analyze():
    start_date = datetime(2023, 1, 1)
    end_date = datetime.now()
    
    print(f"正在获取{stock_symbol}从 {start_date.strftime('%Y-%m-%d')} 到 {end_date.strftime('%Y-%m-%d')} 的数据...\n")
    
    # 下载TQQQ数据
    stock = yf.Ticker(stock_symbol)
    df = stock.history(start=start_date, end=end_date)
    
    if df.empty:
        print("未能获取到数据，请检查网络连接或日期范围")
        return
    
    # 计算EMA 5日和30日均线
    df['EMA5'] = calculate_ema(df['Close'], 5)
    df['EMA30'] = calculate_ema(df['Close'], 30)
    
    # 去除前30天数据(因为EMA30需要足够数据才准确)
    df = df.iloc[30:].copy()
    
    # 识别金叉和死叉信号
    # 金叉: EMA5从下方穿越EMA30 (前一天EMA5<EMA30, 当天EMA5>EMA30)
    # 死叉: EMA5从上方穿越EMA30 (前一天EMA5>EMA30, 当天EMA5<EMA30)
    df['Signal'] = 0  # 0=持有, 1=买入信号, -1=卖出信号
    
    for i in range(1, len(df)):
        prev_idx = df.index[i-1]
        curr_idx = df.index[i]
        
        # 金叉
        if df.loc[prev_idx, 'EMA5'] < df.loc[prev_idx, 'EMA30'] and \
           df.loc[curr_idx, 'EMA5'] > df.loc[curr_idx, 'EMA30']:
            df.loc[curr_idx, 'Signal'] = 1
        # 死叉
        elif df.loc[prev_idx, 'EMA5'] > df.loc[prev_idx, 'EMA30'] and \
             df.loc[curr_idx, 'EMA5'] < df.loc[curr_idx, 'EMA30']:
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
                'shares': shares,
                'capital': capital,
                'profit_pct': 0
            })
            print(f"📈 {idx.strftime('%Y-%m-%d')} 金叉买入 - 价格: ${close_price:.2f}, 买入股数: {shares:.2f}")
        
        # 卖出信号
        elif signal == -1 and position:
            capital = shares * close_price
            profit_pct = ((capital - buy_capital) / buy_capital) * 100
            trades.append({
                'date': idx,
                'type': '卖出',
                'price': close_price,
                'shares': shares,
                'capital': capital,
                'profit_pct': profit_pct
            })
            print(f"📉 {idx.strftime('%Y-%m-%d')} 死叉卖出 - 价格: ${close_price:.2f}, 卖出股数: {shares:.2f}, 资金: ${capital:.2f}, 本次收益: {profit_pct:+.2f}%")
            shares = 0
            position = False
    
    # 如果最后还持仓，按最后价格卖出
    if position:
        final_price = df.iloc[-1]['Close']
        capital = shares * final_price
        profit_pct = ((capital - buy_capital) / buy_capital) * 100
        trades.append({
            'date': df.index[-1],
            'type': '平仓',
            'price': final_price,
            'shares': shares,
            'capital': capital,
            'profit_pct': profit_pct
        })
        print(f"💼 {df.index[-1].strftime('%Y-%m-%d')} 期末平仓 - 价格: ${final_price:.2f}, 资金: ${capital:.2f}, 本次收益: {profit_pct:+.2f}%")
    
    # 计算收益
    total_return = ((capital - initial_capital) / initial_capital) * 100
    
    # 计算买入持有策略收益作为对比
    buy_hold_shares = initial_capital / df.iloc[0]['Close']
    buy_hold_final = buy_hold_shares * df.iloc[-1]['Close']
    buy_hold_return = ((buy_hold_final - initial_capital) / initial_capital) * 100
    
    # 输出回测报告
    print("\n" + "=" * 60)
    print(f"        {stock_symbol} EMA 5/30 金叉死叉策略回测报告")
    print("=" * 60)
    
    print(f"\n📅 回测期间: {df.index[0].strftime('%Y-%m-%d')} 至 {df.index[-1].strftime('%Y-%m-%d')}")
    print(f"📊 共 {len(df)} 个交易日")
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
        print("-" * 80)
        for i, trade in enumerate(trades, 1):
            if trade['type'] == '买入':
                print(f"{i}. {trade['date'].strftime('%Y-%m-%d')} | {trade['type']} | "
                      f"价格: ${trade['price']:.2f} | "
                      f"买入后资金: ${trade['capital']:.2f}")
            else:  # 卖出或平仓
                print(f"{i}. {trade['date'].strftime('%Y-%m-%d')} | {trade['type']} | "
                      f"价格: ${trade['price']:.2f} | "
                      f"卖出后资金: ${trade['capital']:.2f} | "
                      f"本次收益: {trade['profit_pct']:+.2f}%")
        print("-" * 80)
    
    return df, trades

if __name__ == "__main__":
    analyze()

