class ProductApi:
    """商品相关接口"""

    def __init__(self, client):
        self.client = client

    def detail(self, pid):
        return self.client.get("/products/%s" % pid)