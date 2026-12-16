from locust import HttpUser, task, constant


class PingUser(HttpUser):
    host = "http://47.119.188.156"
    wait_time = constant(0)          # 无思考时间：和 JMeter 的 no think time 一致

    @task
    def ping(self):
        with self.client.get("/api/ping", catch_response=True) as r:
            if r.status_code != 200:
                r.failure(f"status={r.status_code}")
            elif r.text.strip() != '{"ok":true}':
                r.failure(f"body={r.text[:50]}")