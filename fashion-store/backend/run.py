import os

from app import create_app

app = create_app()

if __name__ == "__main__":
    port = int(os.getenv("PORT", "5000"))
    # use_reloader=False: Windows start.bat used to leave orphan parent/child PIDs
    # after Locust / double-start, so :5000 looked "dead" or returned 429 forever.
    app.run(
        host="0.0.0.0",
        port=port,
        debug=os.getenv("FLASK_ENV") == "development",
        use_reloader=False,
    )
