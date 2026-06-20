import sentry_sdk

sentry_sdk.init(
    dsn="https://7e75548af66d3f8bf708ce99355e9ead@o4511600188325888.ingest.us.sentry.io/4511600228827136",
    # Add data like request headers and IP for users,
    # see https://docs.sentry.io/platforms/python/data-management/data-collected/ for more info
    send_default_pii=True,
)

division_by_zero = 1 / 0