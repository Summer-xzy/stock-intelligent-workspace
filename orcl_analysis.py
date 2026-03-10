# 基于用户提供数据: 最高 $345.72, 现价 $158

# 关键计算
current_price = 158
historical_high = 345.72

# 回调幅度
decline_pct = (historical_high - current_price) / historical_high * 100
print(f"从历史高点回调: {decline_pct:.1f}%")

# 斐波那契回撤位 (假设低点在 $100 附近，需要确认)
# 如果基于 $345.72 -> $100 计算
low_estimate = 100
diff = historical_high - low_estimate

print("\n=== 斐波那契回撤位 ===")
print(f"0% (高点): ${historical_high:.2f}")
print(f"23.6%: ${low_estimate + diff * 0.764:.2f}")
print(f"38.2%: ${low_estimate + diff * 0.618:.2f}")
print(f"50%: ${low_estimate + diff * 0.5:.2f}")
print(f"61.8%: ${low_estimate + diff * 0.382:.2f}")
print(f"78.6%: ${low_estimate + diff * 0.214:.2f}")
print(f"100% (低点): ${low_estimate:.2f}")

# 当前位置
current_retrace = (historical_high - current_price) / diff * 100
print(f"\n当前价格 $158 对应的回撤位: {current_retrace:.1f}%")
print(f"即 ${low_estimate + diff * (1-current_retrace/100):.2f} 附近")

# 关键价位
print("\n=== 关键价位分析 ===")
print(f"现价: ${current_price}")
print(f"上方阻力: $180 (23.6%), $200, $240 (50%)")
print(f"下方支撑: $140, $120, $100")

# 盈亏比计算
print("\n=== 风险收益评估 ===")
target_1 = 180  # 第一目标
target_2 = 200  # 第二目标
stop_loss = 140  # 止损

risk = current_price - stop_loss
reward_1 = target_1 - current_price
reward_2 = target_2 - current_price

print(f"止损位: ${stop_loss}, 风险: ${risk}")
print(f"目标1: ${target_1}, 收益: ${reward_1}, 盈亏比: {reward_1/risk:.1f}:1")
print(f"目标2: ${target_2}, 收益: ${reward_2}, 盈亏比: {reward_2/risk:.1f}:1")
