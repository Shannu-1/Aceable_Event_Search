from locust import HttpUser, between, task


class EventSearchUser(HttpUser):
    wait_time = between(0.05, 0.15)

    @task
    def search_combined(self):
        self.client.get(
            "/api/events/search/",
            params={"srcaddr": "212.6.1.20", "action": "REJECT", "page_size": 25},
            name="combined search",
        )
