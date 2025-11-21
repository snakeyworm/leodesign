#!/usr/bin/env python3
import sys
import os

sys.path.insert(0, 'app')

from webhook import setup_ngrok, run_webhook_server
import threading
import time

def test_ngrok_setup():
    print("Testing ngrok setup...\n")

    token = os.getenv("NGROK_AUTH_TOKEN")
    if not token:
        print("ERROR: NGROK_AUTH_TOKEN not set")
        print("\nSet it with:")
        print("  export NGROK_AUTH_TOKEN='your_token'")
        print("\nOr pass as argument:")
        print(f"  python {sys.argv[0]} your_token")
        return False

    webhook_thread = threading.Thread(
        target=run_webhook_server,
        daemon=True
    )
    webhook_thread.start()
    print("Webhook server starting...")
    time.sleep(2)

    try:
        public_url = setup_ngrok(token)
        webhook_url = f"{public_url}/webhook/leonardo"

        print("\n" + "="*60)
        print("SUCCESS - NGROK TUNNEL ACTIVE")
        print("="*60)
        print(f"Webhook URL: {webhook_url}")
        print(f"Health Check: {public_url}/health")
        print("="*60)
        print("\nTest the webhook with:")
        print(f"  curl {public_url}/health")
        print("\nExpected response:")
        print('  {"status": "healthy", "pending_generations": 0}')
        print("\nPress Ctrl+C to stop")
        print("="*60 + "\n")

        while True:
            time.sleep(1)

    except KeyboardInterrupt:
        print("\n\nShutting down...")
        return True
    except Exception as e:
        print(f"\nERROR: {e}")
        return False


if __name__ == "__main__":
    if len(sys.argv) > 1:
        os.environ["NGROK_AUTH_TOKEN"] = sys.argv[1]

    test_ngrok_setup()
