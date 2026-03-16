# System Specification: Multiway Notification Service

## 1. System Overview

A cross-platform (Windows & Linux) notification scheduling and delivery system.

* **Language:** Python 3.x
* **Environment Management:** `uv` (Fast Python package installer and resolver)
* **Core Architecture:** Modular design separating the **Scheduler** (trigger logic) from the **Dispatcher** (delivery channels).

## 2. Delivery Channels (Dispatchers)

The system supports extensible notification channels. All channels must implement a common base class interface.

| Channel | Library/Tool | Description & Use Case |
| --- | --- | --- |
| **WeChat** | [`wechatpy`](https://www.google.com/search?q=%5Bhttps://docs.wechatpy.org/zh-cn/stable/%5D(https://docs.wechatpy.org/zh-cn/stable/)) | Sends formatted template messages to specific WeChat users. Requires API credentials. |
| **Pseudo** | Standard `logging` | Writes payload to a local log file. Used for local debugging, testing, and system auditing. |

...(TODO)

## 3. Trigger Mechanisms (Schedulers)

Notifications are triggered based on the following schedule types.

* **`Now`**: Immediate, one-off execution. Added to the front of the queue.
* **`Periodic`**: Interval-based execution (e.g., every `X` seconds, minutes, or hours).
* **`Cron`**: POSIX cron-expression based execution (e.g., `*/5 * * * *` for every 5th minute).
* **`Custom (Callable)`**: Evaluated via a custom function.
* *Implementation Note:* Instead of continuously polling a lambda (which is CPU-intensive), the custom function should act as a generator or return the `datetime` of the *next* valid trigger moment.
* **Pre-built Custom Sub-types:**
* `Daily(time="HH:MM:SS")`: Fires once every 24 hours at the specified local time.
* `Weekdays(days="036", time="HH:MM:SS")`: Fires at the specified time only on target days (e.g., `0`=Sun, `3`=Wed, `6`=Sat).

## 4. CI/CD & Quality Assurance

Automated testing and environment validation will be handled via **GitHub Actions**.

* **Matrix Build:** Workflows must run against both `ubuntu-latest` and `windows-latest`.
* **Environment Setup:** The CI pipeline will use `astral-sh/setup-uv` to bootstrap the `uv` environment.
* **Validation Steps:**
  1. Linting and formatting checks.
  2. Execute unit tests for the Scheduler logic (mocking the time).
  3. Execute unit tests for Dispatchers (using the `Pseudo` logger to verify outputs without hitting network APIs).