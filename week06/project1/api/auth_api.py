import allure

class AuthApi:
    """鉴权相关接口：只负责拼路径和参数，不管怎么发"""

    def __init__(self, client):
        self.client = client

    @allure.step("登录并取回 token")
    def login(self, username, password):
        return self.client.post("/auth/login",
                                json={"username": username, "password": password})

    @allure.step("获取当前登录用户信息")
    def me(self, token=None):
        headers = {"Authorization": "Bearer " + token} if token else {}
        return self.client.get("/auth/me", headers=headers)