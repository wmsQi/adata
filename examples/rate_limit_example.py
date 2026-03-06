# -*- coding: utf-8 -*-
"""
频率限制功能使用示例
"""
from adata.common.utils.sunrequests import sun_requests

# ========== 使用示例 ==========

# 1. 设置默认的频率限制（所有域名）
# 默认是每分钟30次，可以通过以下方式修改：
sun_requests.set_default_rate_limit(30)

# 2. 为特定域名设置频率限制
# 东方财富接口限制为每分钟20次
sun_requests.set_rate_limit("quote.eastmoney.com", 20)

# 同花顺接口限制为每分钟50次
sun_requests.set_rate_limit("stockpage.10jqka.com.cn", 50)

# 新浪接口限制为每分钟40次
sun_requests.set_rate_limit("hq.sinajs.cn", 40)

# 3. 正常发起请求，频率限制会自动生效
# res = sun_requests.request('get', 'https://quote.eastmoney.com/...')

print("频率限制设置示例：")
print("- 默认限制: 30次/分钟")
print("- quote.eastmoney.com (东方财富): 20次/分钟")
print("- stockpage.10jqka.com.cn (同花顺): 50次/分钟")
print("- hq.sinajs.cn (新浪): 40次/分钟")
print("\n所有通过 sun_requests.request() 发起的请求都会自动遵守这些限制")
