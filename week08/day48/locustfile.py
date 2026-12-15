from locust import HttpUser, task, constant


class PingUser(HttpUser):
    host = "http://47.119.188.156"
    wait_time = constant(0)          # 无思考时间：和 JMeter 的 no think time 一致

    @task
    def ping(self):
        self.client.get("/api/ping")