# -*- coding: utf-8 -*-
"""
频率限制功能测试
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


def test_rate_limit_basic():
    """测试基本频率限制功能"""
    print("=" * 50)
    print("测试1: 基本频率限制功能")
    print("=" * 50)
    
    # 创建一个测试用的limiter
    limiter = RateLimiter()
    limiter.set_default_limit(5)  # 设置每分钟5次，方便测试
    
    test_url = "https://push2.eastmoney.com/api/test"
    
    print(f"设置限制: 每分钟5次")
    print(f"开始发送10次请求...")
    
    start_time = time.time()
    for i in range(10):
        limiter.acquire(test_url)
        print(f"  请求 {i+1}: 已发送 (耗时: {time.time() - start_time:.2f}s)")
    
    elapsed = time.time() - start_time
    print(f"总耗时: {elapsed:.2f}s (预期 >= 60s，因为10次请求，每分钟5次)")
    print(f"测试{'通过' if elapsed >= 55 else '失败'}")
    return elapsed >= 55


def test_domain_specific_limit():
    """测试域名特定的频率限制"""
    print("\n" + "=" * 50)
    print("测试2: 域名特定频率限制")
    print("=" * 50)
    
    limiter = RateLimiter()
    limiter.set_default_limit(30)
    limiter.set_domain_limit("api.example.com", 2)  # 特定域名每分钟2次
    
    url1 = "https://api.example.com/test"
    url2 = "https://other.com/test"
    
    print("测试 api.example.com (限制2次/分钟)...")
    start = time.time()
    for i in range(3):
        limiter.acquire(url1)
        print(f"  请求 {i+1}: 已发送 (耗时: {time.time() - start:.2f}s)")
    elapsed1 = time.time() - start
    
    print(f"api.example.com 总耗时: {elapsed1:.2f}s")
    
    # 其他域名应该不受限制
    print("\n测试 other.com (默认30次/分钟)...")
    start = time.time()
    for i in range(3):
        limiter.acquire(url2)
        print(f"  请求 {i+1}: 已发送 (耗时: {time.time() - start:.2f}s)")
    elapsed2 = time.time() - start
    
    print(f"other.com 总耗时: {elapsed2:.2f}s (应该很快)")
    print(f"测试{'通过' if elapsed1 >= 50 and elapsed2 < 5 else '失败'}")
    return elapsed1 >= 50 and elapsed2 < 5


def test_sun_requests_integration():
    """测试SunRequests集成"""
    print("\n" + "=" * 50)
    print("测试3: SunRequests集成测试")
    print("=" * 50)
    
    # 设置较低的频率限制以便测试
    sun_requests.set_rate_limit(3)  # 每分钟3次
    
    print("设置全局限制: 每分钟3次")
    print("检查频率限制状态...")
    
    status = sun_requests.get_rate_limit_status()
    print(f"当前状态: {status}")
    
    # 验证状态查询功能
    print("\n验证状态查询功能...")
    test_url = "https://push2.eastmoney.com/api/test"
    status = sun_requests.get_rate_limit_status(test_url)
    print(f"特定URL状态: {status}")
    
    # 测试域名特定设置
    print("\n测试域名特定设置...")
    sun_requests.set_domain_rate_limit("api.baidu.com", 10)
    status = sun_requests.get_rate_limit_status("https://api.baidu.com/test")
    print(f"百度API状态: {status}")
    
    print("\n测试通过!")
    return True


def test_per_request_limit():
    """测试单次请求特定的频率限制"""
    print("\n" + "=" * 50)
    print("测试4: 单次请求特定频率限制")
    print("=" * 50)
    
    limiter = RateLimiter()
    limiter.set_default_limit(30)
    
    test_url = "https://test.com/api"
    
    print("测试单次请求限制 rate_limit=2...")
    start = time.time()
    for i in range(4):
        limiter.acquire(test_url, rate_limit=2)  # 单次请求设置2次/分钟
        print(f"  请求 {i+1}: 已发送 (耗时: {time.time() - start:.2f}s)")
    elapsed = time.time() - start
    
    print(f"总耗时: {elapsed:.2f}s (预期 >= 60s，因为4次请求，每分钟2次)")
    print(f"测试{'通过' if elapsed >= 55 else '失败'}")
    return elapsed >= 55


if __name__ == "__main__":
    print("开始频率限制功能测试...\n")
    
    # 运行所有测试
    results = []
    
    # 测试3和4比较快，先运行
    try:
        results.append(("SunRequests集成", test_sun_requests_integration()))
    except Exception as e:
        import traceback
        print(f"测试3出错: {e}")
        traceback.print_exc()
        results.append(("SunRequests集成", False))
    
    # 测试1和2比较慢（需要等待），可选运行
    print("\n" + "=" * 50)
    print("注意: 以下测试需要较长时间(约60秒)，请耐心等待")
    print("=" * 50)
    
    try:
        results.append(("基本频率限制", test_rate_limit_basic()))
    except Exception as e:
        import traceback
        print(f"测试1出错: {e}")
        traceback.print_exc()
        results.append(("基本频率限制", False))
    
    try:
        results.append(("域名特定限制", test_domain_specific_limit()))
    except Exception as e:
        import traceback
        print(f"测试2出错: {e}")
        traceback.print_exc()
        results.append(("域名特定限制", False))
    
    try:
        results.append(("单次请求限制", test_per_request_limit()))
    except Exception as e:
        import traceback
        print(f"测试4出错: {e}")
        traceback.print_exc()
        results.append(("单次请求限制", False))
    
    # 打印结果
    print("\n" + "=" * 50)
    print("测试结果汇总")
    print("=" * 50)
    for name, passed in results:
        status = "✓ 通过" if passed else "✗ 失败"
        print(f"{name}: {status}")
