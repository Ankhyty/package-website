import requests
from django.core.cache import cache
from decimal import Decimal

# 汇率换算服务
def get_live_rates():
    """从缓存获取汇率，若失效则从 API 抓取"""
    rates = cache.get('exchange_rates')
    if not rates:
        try:
            # 替换为你申请的免费 API Key
            url = "https://api.exchangerate-api.com/v4/latest/CNY"
            response = requests.get(url, timeout=5)
            if response.status_code == 200:
                rates = response.json().get('rates')
                # 缓存 24 小时
                cache.set('exchange_rates', rates, 86400)
        except Exception as e:
            print(f"汇率抓取失败: {e}")
            # 如果 API 挂了，返回一个保底的硬编码字典
            return {'USD': 6.88, 'JPY': 0.043, 'CNY': 1.0, 'AUD': 4.75}
    return rates

def convert_currency(amount, original_currency, target_currency):
    """换算逻辑"""
    rates = get_live_rates()

    original_currency_rate = rates.get(original_currency)
    target_currency_rate = rates.get(target_currency)

    if original_currency_rate and target_currency_rate:
        # Convert to target currency
        return Decimal(str(amount)) * Decimal(str(target_currency_rate)) / Decimal(str(original_currency_rate))
    else:
        raise ValueError("汇率换算失败，缺少必要的汇率数据")