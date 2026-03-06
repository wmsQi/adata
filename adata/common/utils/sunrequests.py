# -*- coding: utf-8 -*-
"""
代理:https://jahttp.zhimaruanjian.com/getapi/

@desc: adata 请求工具类
@author: 1nchaos
@time:2023/3/30
@log: 封装请求次数
"""

import threading
import time
from collections import deque

from urllib.parse import urlparse

import requests


class SunProxy(object):
    _data = {}
    _instance_lock = threading.Lock()

    def __init__(self):
        pass

    def __new__(cls, *args, **kwargs):
        if not hasattr(SunProxy, "_instance"):
            with SunProxy._instance_lock:
                if not hasattr(SunProxy, "_instance"):
                    SunProxy._instance = object.__new__(cls)

    @classmethod
    def set(cls, key, value):
        cls._data[key] = value

    @classmethod
    def get(cls, key):
        return cls._data.get(key)

    @classmethod
    def delete(cls, key):
        if key in cls._data:
            del cls._data[key]


class RateLimiter:
    """
    基于域名的频率限制器
    默认每分钟每个域名30次请求，可通过方法设置调整
    """
    _instance = None
    _lock = threading.Lock()
    
    # 默认每分钟请求次数
    DEFAULT_REQUESTS_PER_MINUTE = 30
    
    def __new__(cls):
        if cls._instance is None:
            with cls._lock:
                if cls._instance is None:
                    cls._instance = super().__new__(cls)
                    cls._instance._init_storage()
        return cls._instance
    
    def _init_storage(self):
        """初始化存储结构"""
        # 每个域名的请求时间队列 {domain: deque([timestamp, ...])}
        self._domain_requests = {}
        # 每个域名的自定义限制 {domain: max_requests_per_minute}
        self._domain_limits = {}
        # 全局默认限制
        self._default_limit = self.DEFAULT_REQUESTS_PER_MINUTE
        # 线程锁
        self._domain_locks = {}
    
    def _get_domain_lock(self, domain):
        """获取域名的线程锁"""
        if domain not in self._domain_locks:
            with self._lock:
                if domain not in self._domain_locks:
                    self._domain_locks[domain] = threading.Lock()
        return self._domain_locks[domain]
    
    def _get_limit(self, domain):
        """获取域名的请求限制次数"""
        return self._domain_limits.get(domain, self._default_limit)
    
    def set_default_limit(self, requests_per_minute):
        """
        设置全局默认的频率限制
        :param requests_per_minute: 每分钟请求次数
        """
        self._default_limit = max(1, requests_per_minute)
    
    def set_domain_limit(self, domain, requests_per_minute):
        """
        为特定域名设置频率限制
        :param domain: 域名，如 'push2.eastmoney.com'
        :param requests_per_minute: 每分钟请求次数
        """
        self._domain_limits[domain] = max(1, requests_per_minute)
    
    def acquire(self, url, rate_limit=None):
        """
        获取请求许可，如果超过限制则等待
        :param url: 请求的URL
        :param rate_limit: 本次请求的特定限制（可选），默认使用域名配置或全局配置
        """
        domain = urlparse(url).netloc
        if not domain:
            return
        
        limit = rate_limit if rate_limit is not None else self._get_limit(domain)
        limit = max(1, limit)
        
        lock = self._get_domain_lock(domain)
        with lock:
            now = time.time()
            
            if domain not in self._domain_requests:
                self._domain_requests[domain] = deque()
            
            queue = self._domain_requests[domain]
            
            # 清理60秒前的请求记录
            while queue and queue[0] < now - 60:
                queue.popleft()
            
            # 如果当前请求数已达限制，等待直到可以发送
            if len(queue) >= limit:
                # 计算需要等待的时间
                wait_time = queue[0] + 60 - now
                if wait_time > 0:
                    lock.release()
                    time.sleep(wait_time)
                    lock.acquire()
                    # 重新清理和检查
                    now = time.time()
                    while queue and queue[0] < now - 60:
                        queue.popleft()
            
            # 记录本次请求时间
            queue.append(time.time())
    
    def get_status(self, url=None):
        """
        获取频率限制状态
        :param url: 可选，指定URL查看特定域名状态
        :return: 状态字典
        """
        if url:
            domain = urlparse(url).netloc
            if domain in self._domain_requests:
                queue = self._domain_requests[domain]
                now = time.time()
                # 清理过期记录
                while queue and queue[0] < now - 60:
                    queue.popleft()
                return {
                    'domain': domain,
                    'current_requests': len(queue),
                    'limit': self._get_limit(domain),
                    'remaining': max(0, self._get_limit(domain) - len(queue))
                }
            return {'domain': domain, 'current_requests': 0, 'limit': self._get_limit(domain)}
        
        # 返回所有域名状态
        status = {}
        now = time.time()
        for domain, queue in self._domain_requests.items():
            valid_count = sum(1 for t in queue if t >= now - 60)
            status[domain] = {
                'current_requests': valid_count,
                'limit': self._get_limit(domain),
                'remaining': max(0, self._get_limit(domain) - valid_count)
            }
        return status


class SunRequests(object):
    def __init__(self, sun_proxy=None):
        super().__init__()
        self.sun_proxy = sun_proxy
        self._rate_limiter = RateLimiter()
    
    def set_rate_limit(self, requests_per_minute):
        """
        设置全局默认的频率限制（每分钟请求次数）
        :param requests_per_minute: 每分钟请求次数，默认30
        """
        self._rate_limiter.set_default_limit(requests_per_minute)
    
    def set_domain_rate_limit(self, domain, requests_per_minute):
        """
        为特定域名设置频率限制
        :param domain: 域名，如 'push2.eastmoney.com'
        :param requests_per_minute: 每分钟请求次数
        """
        self._rate_limiter.set_domain_limit(domain, requests_per_minute)
    
    def get_rate_limit_status(self, url=None):
        """
        获取频率限制状态
        :param url: 可选，指定URL查看特定域名状态
        :return: 状态字典
        """
        return self._rate_limiter.get_status(url)

    def request(self, method='get', url=None, times=3, retry_wait_time=1588, 
                proxies=None, wait_time=None, rate_limit=None, **kwargs):
        """
        简单封装的请求，参考requests，增加循环次数和次数之间的等待时间
        :param proxies: 代理配置
        :param method: 请求方法： get；post
        :param url: url
        :param times: 次数，int
        :param retry_wait_time: 重试等待时间，毫秒
        :param wait_time: 等待时间：毫秒；表示每个请求的间隔时间，在请求之前等待sleep，主要用于防止请求太频繁的限制。
        :param rate_limit: 频率限制：每分钟请求次数，默认30次；可针对单次请求设置
        :param kwargs: 其它 requests 参数，用法相同
        :return: res
        """
        # 0. 频率限制检查
        if url:
            self._rate_limiter.acquire(url, rate_limit)
        
        # 1. 获取设置代理
        proxies = self.__get_proxies(proxies)
        # 2. 请求数据结果
        res = None
        for i in range(times):
            if wait_time:
                time.sleep(wait_time / 1000)
            res = requests.request(method=method, url=url, proxies=proxies, **kwargs)
            if res.status_code in (200, 404):
                return res
            time.sleep(retry_wait_time / 1000)
            if i == times - 1:
                return res
        return res

    def __get_proxies(self, proxies):
        """
        获取代理配置
        """
        if proxies is None:
            proxies = {}
        is_proxy = SunProxy.get('is_proxy')
        ip = SunProxy.get('ip')
        proxy_url = SunProxy.get('proxy_url')
        if not ip and is_proxy and proxy_url:
            ip = requests.get(url=proxy_url).text.replace('\r\n', '') \
                .replace('\r', '').replace('\n', '').replace('\t', '')
        if is_proxy and ip:
            proxies = {'https': f"http://{ip}", 'http': f"http://{ip}"}
        return proxies


sun_requests = SunRequests()
