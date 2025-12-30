"""
QQQ/TQQQ 熊市反转策略回测程序

策略说明:
- 初始状态: 满仓持有QQQ
- 熊市判断: QQQ周线跌破MA40且RSI低于50，判断进入熊市
- 反转信号: 在熊市中，当QQQ站稳在MA10、MA20、MA40上方，判断迎来反转
- 反转操作: 将QQQ全部转换为TQQQ
- 获利了结: 当TQQQ上涨5倍后，将TQQQ转换回QQQ，继续等待下一个熊市周期
"""

import yfinance as yf
import pandas as pd
from datetime import datetime

def calculate_ma(data, period):
    """计算简单移动平均线 (MA/SMA)"""
    return data.rolling(window=period).mean()

def calculate_ema(data, period):
    """计算指数移动平均线 (EMA)"""
    return data.ewm(span=period, adjust=False).mean()

def calculate_rsi(data, period=14):
    """计算相对强弱指标 (RSI)"""
    delta = data.diff()
    gain = (delta.where(delta > 0, 0)).rolling(window=period).mean()
    loss = (-delta.where(delta < 0, 0)).rolling(window=period).mean()
    
    rs = gain / loss
    rsi = 100 - (100 / (1 + rs))
    return rsi

def is_bear_market(close, ma40, rsi):
    """
    判断是否进入熊市
    条件: QQQ跌破MA40且RSI低于50
    """
    return close < ma40 and rsi < 50

def is_reversal_signal(close, ma10, ma20, ma40):
    """
    判断是否出现反转信号
    条件: QQQ站稳在MA10、MA20、MA40上方
    """
    return close > ma10 and close > ma20 and close > ma40

def should_take_profit(current_price, buy_price, multiplier=5.0):
    """
    判断是否应该获利了结
    条件: 收益达到指定倍数(默认5倍)
    """
    return current_price / buy_price >= multiplier

def print_backtest_report(df_qqq, df_tqqq, trades, initial_capital, capital, holding, total_return, tqqq_buy_price, ma_type="MA"):
    """输出回测报告"""
    qqq_buy_hold_return = (df_qqq.iloc[-1]['Close'] / df_qqq.iloc[0]['Close'] - 1) * 100
    tqqq_buy_hold_return = (df_tqqq.iloc[-1]['Close'] / df_tqqq.iloc[0]['Close'] - 1) * 100
    
    print("\n" + "=" * 70)
    print(f"       QQQ/TQQQ 熊市反转策略回测报告 (周线, {ma_type})")
    print("=" * 70)
    
    print(f"\n📅 回测期间: {df_qqq.index[0].strftime('%Y-%m-%d')} 至 {df_qqq.index[-1].strftime('%Y-%m-%d')}")
    print(f"📊 共 {len(df_qqq)} 周")
    print(f"🔄 转换次数: {len(trades)} 次\n")
    
    print("-" * 70)
    print(f"💰 初始资金: ${initial_capital:,.2f}")
    print(f"💰 最终资金: ${capital:,.2f} (持有 {holding})")
    print(f"📈 策略总收益: {total_return:+.2f}%")
    
    if holding == "TQQQ" and tqqq_buy_price > 0:
        current_tqqq_gain = df_tqqq.iloc[-1]['Close'] / tqqq_buy_price
        print(f"   当前TQQQ收益倍数: {current_tqqq_gain:.2f}x (等待5x)")
    
    print("-" * 70)
    print(f"📊 买入持有策略对比:")
    print(f"   QQQ: ${df_qqq.iloc[0]['Close']:.2f} → ${df_qqq.iloc[-1]['Close']:.2f} ({qqq_buy_hold_return:+.2f}%)")
    print(f"   TQQQ: ${df_tqqq.iloc[0]['Close']:.2f} → ${df_tqqq.iloc[-1]['Close']:.2f} ({tqqq_buy_hold_return:+.2f}%)")
    
    print("-" * 70)
    print(f"🎯 策略 vs QQQ持有: ", end="")
    if total_return > qqq_buy_hold_return:
        print(f"跑赢 {total_return - qqq_buy_hold_return:+.2f}%")
    else:
        print(f"跑输 {total_return - qqq_buy_hold_return:+.2f}%")
    
    print(f"🎯 策略 vs TQQQ持有: ", end="")
    if total_return > tqqq_buy_hold_return:
        print(f"跑赢 {total_return - tqqq_buy_hold_return:+.2f}%")
    else:
        print(f"跑输 {total_return - tqqq_buy_hold_return:+.2f}%")
    
    print("=" * 70)

def print_trade_records(trades):
    """输出详细交易记录"""
    if not trades:
        return
    
    print("\n📋 详细交易记录:")
    print("-" * 90)
    for i, trade in enumerate(trades, 1):
        print(f"{i}. {trade['date'].strftime('%Y-%m-%d')} | {trade['type']} | "
              f"资金: ${trade['capital']:.2f}")
        print(f"   QQQ: ${trade['qqq_price']:.2f} | TQQQ: ${trade['tqqq_price']:.2f}")
        print(f"   {trade['note']}")
        print()
    print("-" * 90)

def print_current_status(holding, state, capital, initial_capital, qqq_buy_price, tqqq_buy_price, df_qqq, df_tqqq):
    """显示当前状态（capital 已经是计算过最终收益的资产）"""
    print(f"\n📌 当前状态:")
    state_desc = '正常(等待熊市)' if state == 'normal' else '熊市(等待反转)' if state == 'bear' else '持有TQQQ(等待5倍)'
    print(f"   状态: {state_desc}")
    
    total_return = (capital / initial_capital - 1) * 100
    
    if holding == "TQQQ" and tqqq_buy_price > 0:
        current_price = df_tqqq.iloc[-1]['Close']
        segment_return = (current_price / tqqq_buy_price - 1) * 100
        print(f"   持仓: TQQQ @ ${tqqq_buy_price:.2f} → ${current_price:.2f} ({segment_return:+.2f}%)")
    elif holding == "QQQ":
        current_price = df_qqq.iloc[-1]['Close']
        segment_return = (current_price / qqq_buy_price - 1) * 100
        print(f"   持仓: QQQ @ ${qqq_buy_price:.2f} → ${current_price:.2f} ({segment_return:+.2f}%)")
    
    print(f"   总资产: ${capital:.2f} ({total_return:+.2f}%)")
    
    # 显示今日QQQ价格和MA值
    qqq_close = df_qqq.iloc[-1]['Close']
    qqq_ma10 = df_qqq.iloc[-1]['MA10']
    qqq_ma20 = df_qqq.iloc[-1]['MA20']
    qqq_ma40 = df_qqq.iloc[-1]['MA40']
    tqqq_close = df_tqqq.iloc[-1]['Close']
    
    print(f"\n📊 本周价格:")
    print(f"   QQQ: ${qqq_close:.2f}  |  TQQQ: ${tqqq_close:.2f}")
    print(f"   MA10: ${qqq_ma10:.2f}  |  MA20: ${qqq_ma20:.2f}  |  MA40: ${qqq_ma40:.2f}")
    
    # 显示上周的收盘价和MA值
    if len(df_qqq) >= 2:
        num = -1
        qqq_close_last = df_qqq.iloc[num]['Close']
        qqq_ma10_last = df_qqq.iloc[num]['MA10']
        qqq_ma20_last = df_qqq.iloc[num]['MA20']
        qqq_ma40_last = df_qqq.iloc[num]['MA40']
        tqqq_close_last = df_tqqq.iloc[num]['Close']
        
        print(f"\n📊 上周价格 ({df_qqq.index[num].strftime('%Y-%m-%d')}):")
        print(f"   QQQ: ${qqq_close_last:.2f}  |  TQQQ: ${tqqq_close_last:.2f}")
        print(f"   MA10: ${qqq_ma10_last:.2f}  |  MA20: ${qqq_ma20_last:.2f}  |  MA40: ${qqq_ma40_last:.2f}")

def analyze(ma_type="MA"):
    """
    运行回测分析
    
    参数:
        ma_type: "MA" 使用简单移动平均线, "EMA" 使用指数移动平均线
    """
    backtest_start = datetime(2020, 1, 1)  # 回测开始日期
    data_start = datetime(backtest_start.year - 1, 1, 1)  # 提前一年获取数据用于计算均线
    end_date = datetime.now()
    
    ma_type = ma_type.upper()
    if ma_type not in ["MA", "EMA"]:
        print("错误: ma_type 必须是 'MA' 或 'EMA'")
        return
    
    print(f"正在获取QQQ和TQQQ从 {data_start.strftime('%Y-%m-%d')} 到 {end_date.strftime('%Y-%m-%d')} 的周线数据...")
    print(f"回测开始日期: {backtest_start.strftime('%Y-%m-%d')}")
    print(f"均线类型: {ma_type}\n")
    
    # 下载QQQ和TQQQ周线数据
    qqq = yf.Ticker("QQQ")
    tqqq = yf.Ticker("TQQQ")
    
    df_qqq_raw = qqq.history(start=data_start, end=end_date, interval='1wk')
    df_tqqq_raw = tqqq.history(start=data_start, end=end_date, interval='1wk')
    
    if df_qqq_raw.empty or df_tqqq_raw.empty:
        print("未能获取到数据，请检查网络连接或日期范围")
        return
    
    # 将周线日期调整到该周的周五（收盘日）
    df_qqq_raw.index = df_qqq_raw.index.tz_localize(None)
    df_tqqq_raw.index = df_tqqq_raw.index.tz_localize(None)
    df_qqq_raw.index = df_qqq_raw.index + pd.to_timedelta((4 - df_qqq_raw.index.dayofweek) % 7, unit='D')
    df_tqqq_raw.index = df_tqqq_raw.index + pd.to_timedelta((4 - df_tqqq_raw.index.dayofweek) % 7, unit='D')
    
    # 根据ma_type选择计算函数
    calc_ma = calculate_ema if ma_type == "EMA" else calculate_ma
    
    # 计算QQQ的均线和RSI
    df_qqq_raw['MA10'] = calc_ma(df_qqq_raw['Close'], 10)
    df_qqq_raw['MA20'] = calc_ma(df_qqq_raw['Close'], 20)
    df_qqq_raw['MA40'] = calc_ma(df_qqq_raw['Close'], 40)
    df_qqq_raw['RSI'] = calculate_rsi(df_qqq_raw['Close'], 14)
    
    # 过滤到backtest_start及之后的数据
    df_qqq = df_qqq_raw[df_qqq_raw.index >= backtest_start].copy()
    df_tqqq = df_tqqq_raw[df_tqqq_raw.index >= backtest_start].copy()
    
    # 对齐两个数据集的日期索引
    common_dates = df_qqq.index.intersection(df_tqqq.index)
    df_qqq = df_qqq.loc[common_dates]
    df_tqqq = df_tqqq.loc[common_dates]
    
    # 状态定义
    # "normal": 正常持有QQQ，等待熊市信号
    # "bear": 熊市中持有QQQ，等待反转信号
    # "tqqq": 反转后持有TQQQ，等待5倍收益
    
    initial_capital = 100  # 初始资金
    capital = initial_capital
    holding = "QQQ"
    state = "normal"
    qqq_buy_price = df_qqq.iloc[0]['Close']  # 记录QQQ买入价格
    tqqq_buy_price = 0  # 记录TQQQ买入价格
    trades = []  # 交易记录
    
    print(f"📊 初始状态: {df_qqq.index[0].strftime('%Y-%m-%d')} 以 ${qqq_buy_price:.2f} 买入 QQQ，资金: ${capital:.2f}")
    print(f"{'='*70}\n")
    
    for i in range(len(df_qqq)):
        curr_idx = df_qqq.index[i]
        
        qqq_close = df_qqq.loc[curr_idx, 'Close']
        qqq_ma10 = df_qqq.loc[curr_idx, 'MA10']
        qqq_ma20 = df_qqq.loc[curr_idx, 'MA20']
        qqq_ma40 = df_qqq.loc[curr_idx, 'MA40']
        qqq_rsi = df_qqq.loc[curr_idx, 'RSI']
        tqqq_close = df_tqqq.loc[curr_idx, 'Close']
        
        # 跳过MA40还未计算出来的数据
        if pd.isna(qqq_ma40) or pd.isna(qqq_rsi):
            continue
        
        # 状态机逻辑
        if state == "normal" and holding == "QQQ":
            # 判断是否进入熊市
            if is_bear_market(qqq_close, qqq_ma40, qqq_rsi):
                state = "bear"
                segment_return = (qqq_close / qqq_buy_price - 1) * 100
                total_value = capital * (qqq_close / qqq_buy_price)
                total_return = (total_value / initial_capital - 1) * 100
                
                print(f"🐻 {curr_idx.strftime('%Y-%m-%d')} 进入熊市判断")
                print(f"   QQQ: ${qqq_close:.2f} < MA40: ${qqq_ma40:.2f}, RSI: {qqq_rsi:.1f}")
                print(f"   持仓: QQQ @ ${qqq_buy_price:.2f} → ${qqq_close:.2f} ({segment_return:+.2f}%)")
                print(f"   总资产: ${total_value:.2f} ({total_return:+.2f}%)")
                print()
        
        elif state == "bear" and holding == "QQQ":
            # 在熊市中等待反转信号
            if is_reversal_signal(qqq_close, qqq_ma10, qqq_ma20, qqq_ma40):
                # 反转信号! 将QQQ转换为TQQQ
                segment_return = (qqq_close / qqq_buy_price - 1) * 100
                capital = capital * (qqq_close / qqq_buy_price)  # 更新资金为当前QQQ价值
                total_return = (capital / initial_capital - 1) * 100
                tqqq_buy_price = tqqq_close
                
                trades.append({
                    'date': curr_idx,
                    'type': 'QQQ→TQQQ',
                    'qqq_price': qqq_close,
                    'tqqq_price': tqqq_close,
                    'capital': capital,
                    'note': f'反转信号：QQQ站稳三均线上方'
                })
                
                print(f"🚀 {curr_idx.strftime('%Y-%m-%d')} 反转信号! QQQ站稳三均线上方")
                print(f"   QQQ: ${qqq_close:.2f} > MA10: ${qqq_ma10:.2f}, MA20: ${qqq_ma20:.2f}, MA40: ${qqq_ma40:.2f}, RSI: {qqq_rsi:.1f}")
                print(f"   操作: QQQ @ ${qqq_close:.2f} → TQQQ @ ${tqqq_close:.2f}")
                print(f"   持仓: QQQ @ ${qqq_buy_price:.2f} → ${qqq_close:.2f} ({segment_return:+.2f}%)")
                print(f"   总资产: ${capital:.2f} ({total_return:+.2f}%)")
                print()
                
                holding = "TQQQ"
                state = "tqqq"
        
        elif state == "tqqq" and holding == "TQQQ":
            # 持有TQQQ，等待5倍收益
            if should_take_profit(tqqq_close, tqqq_buy_price):
                segment_return = (tqqq_close / tqqq_buy_price - 1) * 100
                capital = capital * (tqqq_close / tqqq_buy_price)  # 更新资金
                total_return = (capital / initial_capital - 1) * 100
                
                trades.append({
                    'date': curr_idx,
                    'type': 'TQQQ→QQQ',
                    'qqq_price': qqq_close,
                    'tqqq_price': tqqq_close,
                    'capital': capital,
                    'note': f'TQQQ获利{segment_return:.1f}%，转换回QQQ'
                })
                
                print(f"💰 {curr_idx.strftime('%Y-%m-%d')} TQQQ达到5倍收益!")
                print(f"   操作: TQQQ @ ${tqqq_close:.2f} → QQQ @ ${qqq_close:.2f}")
                print(f"   持仓: TQQQ @ ${tqqq_buy_price:.2f} → ${tqqq_close:.2f} ({segment_return:+.2f}%)")
                print(f"   总资产: ${capital:.2f} ({total_return:+.2f}%)")
                print()
                
                holding = "QQQ"
                state = "normal"
                qqq_buy_price = qqq_close  # 记录新的QQQ买入价格
                tqqq_buy_price = 0
    
    # 计算最终资产
    if holding == "TQQQ" and tqqq_buy_price > 0:
        # 如果还持有TQQQ，按当前价格计算最终资金
        current_gain = df_tqqq.iloc[-1]['Close'] / tqqq_buy_price
        capital = capital * current_gain
    elif holding == "QQQ":
        # 如果持有QQQ，按当前价格计算最终资金
        capital = capital * (df_qqq.iloc[-1]['Close'] / qqq_buy_price)
    
    total_return = ((capital - initial_capital) / initial_capital) * 100
    
    # 输出报告
    print_backtest_report(df_qqq, df_tqqq, trades, initial_capital, capital, holding, total_return, tqqq_buy_price, ma_type)
    # print_trade_records(trades)
    print_current_status(holding, state, capital, initial_capital, qqq_buy_price, tqqq_buy_price, df_qqq, df_tqqq)
    
    return df_qqq, df_tqqq, trades

if __name__ == "__main__":
    analyze("MA")

