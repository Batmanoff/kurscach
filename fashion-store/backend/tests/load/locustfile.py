"""Нагрузочный сценарий Locust для публичных маршрутов Swaga.

Пример:
  locust -f tests/load/locustfile.py --host http://127.0.0.1:5000 \\
         --headless -u 10 -r 2 -t 30s --csv reports/load
"""
from locust import HttpUser, between, task


class SwagaVisitor(HttpUser):
    wait_time = between(0.5, 1.5)

    @task(3)
    def home(self):
        self.client.get("/")

    @task(3)
    def catalog(self):
        self.client.get("/catalog")

    @task(2)
    def health(self):
        self.client.get("/api/health")

    @task(1)
    def login_page(self):
        self.client.get("/login")
