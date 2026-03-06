# -*- coding: utf-8 -*-
"""
测试频率限制功能
"""
import time
import threading
import sys
import os

# 添加项目根目录到路径
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from adata.common.utils.sunrequests import RateLimiter, SunRequests, sun_requests


def test_rate_limiter_basic():
    """测试基本的频率限制功能"""
    print("=== 测试基本频率限制功能 ===")

    # 创建一个新的限制器实例（绕过单例）
    limiter = object.__new__(RateLimiter)
    limiter._init()
    limiter._window_seconds = 2  # 使用2秒窗口以便快速测试
    limiter._default_limit = 3  # 每2秒3次请求

    url = "https://quote.eastmoney.com/test"

    start_time = time.time()
    for i in range(5):
        limiter.acquire(url)
        print(f"请求 {i+1}: {time.time() - start_time:.2f}秒")

    elapsed = time.time() - start_time
    print(f"总耗时: {elapsed:.2f}秒")
    # 前3次应该很快，后2次应该等待
    # 由于窗口是2秒，第4次请求需要等待约2秒
    assert elapsed >= 1.5, f"频率限制未生效，总耗时 {elapsed} 秒"
    print("✓ 基本频率限制测试通过\n")


def test_rate_limiter_domain_specific():
    """测试特定域名的频率限制"""
    print("=== 测试特定域名的频率限制 ===")

    limiter = object.__new__(RateLimiter)
    limiter._init()
    limiter._window_seconds = 2  # 2秒窗口
    limiter.set_limit("quote.eastmoney.com", 2)  # 东方财富每2秒2次
    limiter.set_limit("stockpage.10jqka.com.cn", 10)  # 同花顺每2秒10次

    url1 = "https://quote.eastmoney.com/test1"
    url2 = "https://stockpage.10jqka.com.cn/test2"

    start_time = time.time()
    for i in range(4):
        limiter.acquire(url1)  # 东方财富，限制2次/2秒
        print(f"东方财富请求 {i+1}: {time.time() - start_time:.2f}秒")

    elapsed = time.time() - start_time
    print(f"东方财富总耗时: {elapsed:.2f}秒")
    assert elapsed >= 2, f"东方财富频率限制未生效，总耗时 {elapsed} 秒"

    start_time2 = time.time()
    for i in range(5):
        limiter.acquire(url2)  # 同花顺，限制10次/2秒
        print(f"同花顺请求 {i+1}: {time.time() - start_time2:.2f}秒")

    elapsed2 = time.time() - start_time2
    print(f"同花顺总耗时: {elapsed2:.2f}秒")
    # 同花顺限制10次，5次请求应该很快
    assert elapsed2 < 1, f"同花顺频率限制异常，总耗时 {elapsed2} 秒"
    print("✓ 特定域名频率限制测试通过\n")


def test_sun_requests_rate_limit():
    """测试 SunRequests 的频率限制设置方法"""
    print("=== 测试 SunRequests 频率限制设置 ===")

    # 创建新的 SunRequests 实例
    sr = SunRequests()

    # 设置默认限制
    sr.set_default_rate_limit(10)

    # 设置特定域名限制
    sr.set_rate_limit("quote.eastmoney.com", 5)

    print("✓ SunRequests 频率限制设置成功")
    print("  - 默认限制: 10次/分钟")
    print("  - quote.eastmoney.com 限制: 5次/分钟\n")


def test_thread_safety():
    """测试线程安全性"""
    print("=== 测试线程安全性 ===")

    limiter = object.__new__(RateLimiter)
    limiter._init()
    limiter._window_seconds = 2  # 2秒窗口
    limiter.set_default_limit(3)  # 每2秒3次

    url = "https://example.com/test"
    results = []
    lock = threading.Lock()

    def make_request():
        limiter.acquire(url)
        with lock:
            results.append(time.time())

    threads = []
    start_time = time.time()
    for i in range(5):
        t = threading.Thread(target=make_request)
        threads.append(t)
        t.start()

    for t in threads:
        t.join()

    elapsed = time.time() - start_time
    print(f"5个线程并发请求总耗时: {elapsed:.2f}秒")
    # 限制3次/2秒，5次请求应该需要等待
    assert elapsed >= 1.5, f"线程安全测试失败，总耗时 {elapsed} 秒"
    print("✓ 线程安全测试通过\n")


def test_domain_extraction():
    """测试域名提取功能"""
    print("=== 测试域名提取功能 ===")

    limiter = object.__new__(RateLimiter)
    limiter._init()

    test_cases = [
        ("https://quote.eastmoney.com/test", "quote.eastmoney.com"),
        ("https://stockpage.10jqka.com.cn/test", "stockpage.10jqka.com.cn"),
        ("http://www.baidu.com", "www.baidu.com"),
        ("https://api.example.com:8080/path", "api.example.com:8080"),
    ]

    for url, expected in test_cases:
        result = limiter._get_domain(url)
        assert result == expected, f"域名提取错误: {url} -> {result}, 期望 {expected}"
        print(f"✓ {url} -> {result}")

    print("✓ 域名提取测试通过\n")


if __name__ == "__main__":
    print("开始频率限制功能测试...\n")

    test_rate_limiter_basic()
    test_rate_limiter_domain_specific()
    test_sun_requests_rate_limit()
    test_thread_safety()
    test_domain_extraction()

    print("=== 所有测试通过! ===")
