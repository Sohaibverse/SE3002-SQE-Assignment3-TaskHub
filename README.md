# SE3002 — Software Quality Engineering (Assignment 3)
## TaskHub: Student Task & Assignment Manager (Python Flask Web App + REST API)

[![Course](https://img.shields.io/badge/Course-SE3002_Software_Quality_Engineering-1e3a8a)](https://github.com/Sohaibverse/SE3002-SQE-Assignment3-TaskHub)
[![Python](https://img.shields.io/badge/Python-3.12%2B-2563eb)](https://www.python.org/)
[![Flask](https://img.shields.io/badge/Flask-3.1-16a34a)](https://flask.palletsprojects.com/)
[![Selenium](https://img.shields.io/badge/Selenium-WebDriver_JS-f59e0b)](https://www.selenium.dev/)

---

### 1. Project Overview & Three Functional Features
**TaskHub** is a Python Flask web-based application with accessible source code, an interactive HTML5 web interface, and RESTful JSON APIs designed and tested for **SE3002 Software Quality Engineering (Assignment 3)**.

1. **Feature 1: User Authentication & Account Lockout State Machine**
   - Supports User Login (`POST /login`, `POST /api/auth/login`), User Registration (`POST /register`), Logout (`GET /logout`), and a 4-state Account Lockout State Machine (`UNREGISTERED` → `ACTIVE` → `LOGGED_IN` / `LOCKED` after 3 failed login attempts).
2. **Feature 2: Task CRUD Operations & Urgency Score Engine**
   - Create, Read, Update/Toggle Status, and Delete tasks (`POST /tasks/create`, `GET/POST/PUT/DELETE /api/tasks`) with strict boundary validation (`Title: 3–50 chars`, `Priority: Low/Medium/High`, `Due Days: 1–365`, `Estimated Hours: 1–100`) and automated Urgency Score computation (`calculate_urgency_score`).
3. **Feature 3: Multi-Criteria Search, Filter & Input Sanitization**
   - Filter tasks by keyword (`q`), priority level (`High`, `Medium`, `Low`), and status (`Pending`, `In Progress`, `Completed`) with XSS/SQLi query payload protection.

---

### 2. Repository Structure & Deliverables Mapping

| Assignment Deliverable | File / Directory Location | Description |
| :--- | :--- | :--- |
| **Testing Report (PDF)** | [`SE3002_SQE_Assignment3_Testing_Report.pdf`](./SE3002_SQE_Assignment3_Testing_Report.pdf) | Complete report with test scenarios, EP/BVA/Decision Table/State Transition diagrams, CFG, Cyclomatic Complexity, test execution logs, defect report (`DEF-01`), screenshots, and final summary. |
| **Web Application Source** | [`app.py`](./app.py) & [`templates/index.html`](./templates/index.html) | Python Flask web application + REST APIs + white-box target function `calculate_urgency_score()`. |
| **Task 4: Selenium Scripts (JS)** | [`selenium/taskhub_selenium_tests.js`](./selenium/taskhub_selenium_tests.js) | JavaScript Selenium WebDriver test suite automating 4 test cases (positive & negative) with explicit waits and screenshot capture. |
| **Task 4: Selenium Screenshots** | [`selenium/screenshots/`](./selenium/screenshots/) | Captured browser execution PNG screenshots (`TC01`, `TC02`, `TC05`, `TC11`). |
| **Task 5: Postman Collection** | [`postman/TaskHub_Postman_Collection.json`](./postman/TaskHub_Postman_Collection.json) | Exported Postman Collection v2.1 testing `GET`, `POST` (Positive & Negative), `PUT`, and `DELETE` with HTTP status and JSON response assertions. |
| **Task 5: Postman Results** | [`postman/Postman_Execution_Results.json`](./postman/Postman_Execution_Results.json) | Executed assertion log across all 5 API requests (10/10 assertions passed). |
| **Task 6: JMeter Test Plan** | [`jmeter/TaskHub_Load_Test_Plan.jmx`](./jmeter/TaskHub_Load_Test_Plan.jmx) | Apache JMeter `.jmx` Test Plan configured for **5** and **20** concurrent virtual users on `GET /api/tasks`. |
| **Task 6: JMeter Results** | [`jmeter/results_5_users.jtl`](./jmeter/results_5_users.jtl), [`jmeter/results_20_users.jtl`](./jmeter/results_20_users.jtl) | Raw JMeter `.jtl` execution logs and performance comparison summary (`JMeter_Performance_Comparison.json`). |
| **Diagrams & Charts** | [`diagrams/`](./diagrams/) | High-resolution State Transition Diagram, Control Flow Graph (CFG), and JMeter Performance Comparison Chart. |

---

### 3. Setup and Execution Instructions

#### A. Run the Flask Web Application Locally
```bash
pip install flask requests
python app.py
```
The web dashboard and REST API will start at `http://127.0.0.1:5000`.
- **Default Login Credentials:** Username: `sohaib` | Password: `Password123`

#### B. Run the Automated Verification Suite (Black-Box, White-Box, API & Load Tests)
```bash
python run_all_verifications.py
```

#### C. Run Selenium WebDriver JavaScript Automation (Task 4)
```bash
cd selenium
npm install
npm test
```

#### D. Run Postman Collection (Task 5)
1. Open **Postman** → Click **Import** → Select `postman/TaskHub_Postman_Collection.json`.
2. Click **Run Collection** to execute all 5 requests (`GET`, `POST`, `Negative POST`, `PUT`, `DELETE`) and verify all 10 JavaScript test assertions pass.

#### E. Run Apache JMeter Load Test Plan (Task 6)
1. Open **Apache JMeter** → **File → Open** → Select `jmeter/TaskHub_Load_Test_Plan.jmx`.
2. Press **Start** (or run in CLI mode: `jmeter -n -t jmeter/TaskHub_Load_Test_Plan.jmx -l jmeter/results.jtl`).

---

### 4. Summary of Testing Results (Task 8)
- **Task 1 & 3 (Black-Box Testing):** 12 Test Cases covering Equivalence Partitioning, Boundary Value Analysis, Decision Table, State Transition, Scenario-Based, and Error Guessing → **11 Passed, 1 Failed (`TC-06` logged as Defect `DEF-01`)**.
- **Task 2 (White-Box Testing):** Control Flow Graph (CFG) with Cyclomatic Complexity $V(G) = 7$; **5/5 Basis Path test cases Passed**.
- **Task 4 (Selenium WebDriver JS):** **4/4 Automated UI tests Passed** (Positive & Negative cases with explicit waits and screenshots).
- **Task 5 (Postman API Testing):** **5/5 Requests (10/10 assertions) Passed** across `GET`, `POST`, `PUT`, `DELETE`.
- **Task 6 (JMeter Load Testing):**
  - **5 Concurrent Virtual Users:** Avg Response Time = `18.71 ms`, P95 = `23.38 ms`, Throughput = `248.56 req/s`, Error Rate = `0.0%`.
  - **20 Concurrent Virtual Users:** Avg Response Time = `73.61 ms`, P95 = `83.69 ms`, Throughput = `245.46 req/s`, Error Rate = `0.0%`.
