class ProductApi:
    """商品相关接口"""

    def __init__(self, client):
        self.client = client

    def detail(self, pid):
        return self.client.get("/products/%s" % pid)

    def list(self, limit=None, skip=None):
        params = {}
        if limit is not None:          # ← 千万别写成 if limit:
            params["limit"] = limit
        if skip is not None:
            params["skip"] = skip
        return self.client.get("/products", params=params)

    def search(self, q=None):
        params = {"q": q} if q is not None else {}
        return self.client.get("/products/search", params=params)