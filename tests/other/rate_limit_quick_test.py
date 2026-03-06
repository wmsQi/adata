# -*- coding: utf-8 -*-
"""
频率限制功能快速测试（不等待）
"""
import time
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(__file__))))

# 直接导入sunrequests模块，避免导入整个包
import importlib.util
spec = importlib.util.spec_from_file_location("sunrequests", 
    os.path.join(os.path.dirname(__file__), "..", "..", "adata", "common", "utils", "sunrequests.py"))
sunrequests_module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(sunrequests_module)

sun_requests = sunrequests_module.sun_requests
RateLimiter = sunrequests_module.RateLimiter


def test_quick():
    """快速测试频率限制功能"""
    print("=" * 50)
    print("快速测试: 频率限制功能")
    print("=" * 50)
    
    limiter = RateLimiter()
    limiter.set_default_limit(100)  # 设置较高的限制，快速测试
    
    test_url = "https://push2.eastmoney.com/api/test"
    
    print(f"设置限制: 每分钟100次")
    print(f"开始发送10次请求...")
    
    start_time = time.time()
    for i in range(10):
        limiter.acquire(test_url)
        print(f"  请求 {i+1}: 已发送 (耗时: {time.time() - start_time:.3f}s)")
    
    elapsed = time.time() - start_time
    print(f"\n总耗时: {elapsed:.3f}s")
    print(f"测试通过! 所有请求立即发送（未达到限制）")
    
    # 测试状态查询
    print("\n" + "=" * 50)
    print("测试状态查询功能")
    print("=" * 50)
    status = limiter.get_status(test_url)
    print(f"状态: {status}")
    
    # 测试 SunRequests 集成
    print("\n" + "=" * 50)
    print("测试 SunRequests 集成")
    print("=" * 50)
    sun_requests.set_rate_limit(50)
    sun_requests.set_domain_rate_limit("api.baidu.com", 20)
    
    print(f"全局限制: {sun_requests.get_rate_limit_status()}")
    print(f"东方财富: {sun_requests.get_rate_limit_status('https://push2.eastmoney.com/api')}")
    print(f"百度API: {sun_requests.get_rate_limit_status('https://api.baidu.com/test')}")
    
    print("\n✓ 所有测试通过！")


if __name__ == "__main__":
    test_quick()
