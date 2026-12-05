from locust import HttpUser, between, task


class LibraryBookUser(HttpUser):
    wait_time = between(0.5, 1.5)
    counter = 0

    @task(8)
    def get_books(self):
        self.client.get("/books", name="GET /books")

    @task(2)
    def create_book(self):
        self.counter += 1
        payload = {
            "title": f"Book {self.counter}",
            "author": "Test Author",
        }
        self.client.post("/books", json=payload, name="POST /books")