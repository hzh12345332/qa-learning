import requests
from decorators import timer

class ApiClient:
    """一个最小的接口客户端：统一 baseUrl / token / timeout"""

    def __init__(self, base_url, token=None, timeout=10):
        self.base_url = base_url.rstrip("/")
        self.timeout = timeout
        self.session = requests.Session()
        if token:
            self.session.headers["Authorization"] = "Bearer %s" % token

    def _url(self, path):
        return self.base_url + "/" + path.lstrip("/")

    @timer
    def get(self, path, **params):
        return self.session.get(self._url(path), params=params, timeout=self.timeout)

    @timer
    def post(self, path, json=None, **params):
        return self.session.post(self._url(path), json=json,
                                 params=params, timeout=self.timeout)

    def close(self):
        self.session.close()

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        self.close()               # ← 无论怎么退出都关
        return False               # ← 不吞异常

if __name__ == "__main__":
    with ApiClient("https://httpbin.org/", token="token") as client:
        print("① URL 拼接:", client._url("/get"))                  # 看有没有 //
        print("② Authorization:", client.session.headers.get("Authorization"))
        r1 = client.get("/get", userId=1)
        r2 = client.get("/get", userId=2)                          # 两次 → 两条 [timer]

