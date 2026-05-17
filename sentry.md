## Install

Install `sentry-sdk` from PyPI:

```bash
uv add "sentry-sdk" "fastapi"
```

## Configure SDK

If you have the `fastapi` package in your dependencies, the FastAPI integration will be enabled automatically when you initialize the Sentry SDK. Initialize the Sentry SDK before your app has been initialized:

```python


from fastapi import FastAPI
import sentry_sdk

sentry_sdk.init(
    dsn="https://0e41dd3d32d6af158122922be7303057@o4511393614790656.ingest.de.sentry.io/4511393631764560",
    # Add data like request headers and IP for users,
    # see https://docs.sentry.io/platforms/python/data-management/data-collected/ for more info
    send_default_pii=True,
    # Enable sending logs to Sentry
    enable_logs=True,
    # Set traces_sample_rate to 1.0 to capture 100%
    # of transactions for tracing.
    traces_sample_rate=1.0,
    # Set profile_session_sample_rate to 1.0 to profile 100%
    # of profile sessions.
    profile_session_sample_rate=1.0,
    # Set profile_lifecycle to "trace" to automatically
    # run the profiler on when there is an active transaction
    profile_lifecycle="trace",
)

app = FastAPI()

```

Alternatively, you can also explicitly control continuous profiling or use transaction profiling. See our [documentation](https://docs.sentry.io/platforms/python/profiling/) for more information.

The above configuration captures both error and performance data. To reduce the volume of performance data captured, change `traces_sample_rate` to a value between 0 and 1.

## Verify

You can easily verify your Sentry installation by creating a route that triggers an error:

```python

@app.get("/sentry-debug")
async def trigger_error():
    division_by_zero = 1 / 0

```

You can send logs to Sentry using the Sentry logging APIs:

```python
import sentry_sdk

# Send logs directly to Sentry
sentry_sdk.logger.info('This is an info log message')
sentry_sdk.logger.warning('This is a warning message')
sentry_sdk.logger.error('This is an error message')
```

You can also use Python's built-in logging module, which will automatically forward logs to Sentry:

```python
import logging

# Your existing logging setup
logger = logging.getLogger(__name__)

# These logs will be automatically sent to Sentry
logger.info('This will be sent to Sentry')
logger.warning('User login failed')
logger.error('Something went wrong')
```

Send test metrics from your app to verify metrics are arriving in Sentry.

```python
from sentry_sdk import metrics

# Emit metrics
metrics.count("checkout.failed", 1)
metrics.gauge("queue.depth", 42)
metrics.distribution("cart.amount_usd", 187.5)
```

When you open [http://localhost:8000/sentry-debug/](http://localhost:8000/sentry-debug/) with your browser, a transaction in the Performance section of Sentry will be created.Additionally, an error event will be sent to Sentry and will be connected to the transaction.It takes a couple of moments for the data to appear in Sentry.