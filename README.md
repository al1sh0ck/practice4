# SIS 4 — Performance Test: Smart Library API

## How to Run and Reproduce

1. **Install dependencies** (from the project root):

`pip install -r requirements.txt`

2. **Start the target server** (Terminal 1, local only on `127.0.0.1:8000`, single worker):

`uvicorn main:app --host 127.0.0.1 --port 8000 --workers 1`

3. **Run the headless load tests** (Terminal 2, saves CSV files under `results/`):

`mkdir -p results && locust -f locustfile.py --host http://127.0.0.1:8000 --headless --users 25 --spawn-rate 5 --run-time 45s --csv results/u25 && locust -f locustfile.py --host http://127.0.0.1:8000 --headless --users 100 --spawn-rate 20 --run-time 45s --csv results/u100 && locust -f locustfile.py --host http://127.0.0.1:8000 --headless --users 200 --spawn-rate 40 --run-time 45s --csv results/u200`

## 1. Target Under Test & Changes
- **Target:** Local FastAPI service (`Smart Library API`, `127.0.0.1:8000`) based on the layered structure (`controllers`, `services`, `repositories`, `models`, `dependencies`).
- **Changes made:** Added `time.sleep(0.03)` (30 ms simulated I/O/processing delay) inside both `BookService.create_book` and `BookService.get_books`, and ran Uvicorn with `--workers 1` on `127.0.0.1:8000`.
- **Environment:** Local machine (`127.0.0.1`), CPU: Intel Core i5-10400F @ 2.90 GHz, GPU: NVIDIA GeForce RTX 2060 SUPER, RAM: 32 GB; single Uvicorn worker (`--workers 1`), synchronous FastAPI endpoints running in AnyIO worker threadpool, Locust in `--headless` mode.
- **Data volume:** Started with an empty in-memory `BookRepository` and appended books during `POST /books` calls across runs (up to ~2,634 total created books across the 25, 100, and 200 user runs: 174 + 812 + 1648).

## 2. Workload Model
- **Operations & mix:**
  - `GET /books` — weight `8` (80% of tasks)
  - `POST /books` — weight `2` (20% of tasks, payload `{"title": "Book <n>", "author": "Test Author"}`)
- **Think time:** `between(0.5, 1.5)` seconds (average ~`1.0 s`).
- **Source of mix:** Assumed workload mix (80% reads / 20% creates) because no real production analytics exist for this local project.

## 3. Performance Requirement (Six-Part Form)
With **100 concurrent users** on **mixed `GET /books` (80%) and `POST /books` (20%) with 1.0 s average think time**: **p95 under 60 ms**, **p99 under 100 ms**, **error rate under 1%**, sustained for **45 s**, on **local `127.0.0.1` (`uvicorn --workers 1`, `time.sleep(0.03)` in `BookService`, i5-10400F, RTX 2060 SUPER, 32 GB RAM)** with **in-memory `BookRepository` (0 to ~2,600 books)**.

## 4. Load Test Execution
All runs used `--headless --run-time 45s --csv` against `http://127.0.0.1:8000`:
- **u25:** 25 users, spawn rate 5 (`results/u25_stats.csv`, `results/u25_stats_history.csv`)
- **u100:** 100 users, spawn rate 20 (`results/u100_stats.csv`, `results/u100_stats_history.csv`)
- **u200:** 200 users, spawn rate 40 (`results/u200_stats.csv`, `results/u200_stats_history.csv`)

## 5. Results (Aggregated)

| Load level | Throughput (req/s) | p50 (ms) | p95 (ms) | p99 (ms) | Error rate |
|---|---:|---:|---:|---:|---:|
| 25 users (spawn 5, 45s) | 23.62 | 33 | 36 | 39 | 0.00% |
| 100 users (spawn 20, 45s) | 92.63 | 33 | 36 | 51 | 0.00% |
| 200 users (spawn 40, 45s) | 186.97 | 35 | 44 | 80 | 0.00% |

*(Note: In Locust CSVs, `Requests/s` is 23.618 for `u25`, 92.631 for `u100`, and 186.973 for `u200`; total requests were 1,050, 4,136, and 8,350 with 0 failures.)*

## 6. Prediction and Gap Explanation
- **Written before running:**
  - Expected response time at low load $W \approx 0.03\text{ s}$ (30 ms sleep) plus ~`1.0 s` average think time $\rightarrow$ ~`0.97 req/s` per virtual user.
  - Offered load scales roughly linearly with users up to saturation: ~`24 req/s` at 25 users, ~`97 req/s` at 100 users, ~`194 req/s` at 200 users.
  - With FastAPI's default AnyIO threadpool (40 threads) and ~`30 ms` service sleep per request, threadpool saturation was expected around ~`1,300 req/s` (far above 200 users), so no hard bottleneck knee was expected at 200 users, only slight tail latency growth.
- **How close & why it differed:**
  - Throughput matched closely: **23.62 vs ~24 req/s** at 25 users, **92.63 vs ~97 req/s** at 100 users, and **186.97 vs ~194 req/s** at 200 users.
  - Latency stayed near the 30 ms sleep floor at 25 and 100 users (`p50 = 33 ms`, `p95 = 36 ms`), and rose slightly at 200 users (`p50 = 35 ms`, `p95 = 44 ms`, `p99 = 80 ms`, max `184 ms` on `GET /books`).
  - The small gap vs. ideal ~`1 req/s` per user comes from random `between(0.5, 1.5)` think time sampling, HTTP/request overhead, thread scheduling/contention on a single machine running both Locust and Uvicorn, and growing list size in memory during `GET /books`.

## 7. Conclusion
- **Knee:** Not reached yet up to **200 concurrent users (~186.97 req/s)**—throughput still scales almost proportionally with user count and errors remain `0.00%`, though `p95` (36 -> 44 ms) and `p99` (51 -> 80 ms) begin climbing at 200 users.
- **Next investigation in a real system:** Test higher user counts (e.g., 300–500+ users or lower think time) to find the actual saturation knee, replace `time.sleep` with real DB queries and check connection pool / threadpool limits, and measure memory/serialization cost of `GET /books` as stored items grow.

## AI Appendix
- **Prompts used:**
  - Asked to brainstorm step-by-step execution for the assignment, adapt the test to the local Smart Library API project, provide headless Locust commands, and help process CSV test data into the report.
- **Raw output / assistance provided:**
  - Brainstormed the step-by-step workflow, suggested adding a simulated delay (`time.sleep(0.03)`) in `BookService` to observe load behavior locally, provided `locustfile.py` and one-line headless commands, and helped interpret/organize the CSV metrics into the report structure.
- **What I changed and why:**
  - Added `time.sleep(0.03)` in `BookService.create_book` and `BookService.get_books` as advised, ran the three 45s headless tests (`25`, `100`, `200` users) on my local machine (i5-10400F, RTX 2060 SUPER, 32 GB RAM), selected the relevant CSV files (`*_stats.csv` and `*_stats_history.csv`), and verified the reported metrics directly from the CSV output.