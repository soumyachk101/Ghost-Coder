import time
import json
import logging
from pathlib import Path
from watchdog.observers import Observer
from watchdog.events import FileSystemEventHandler
import httpx
import asyncio

logger = logging.getLogger("ghost-coder.ingestor")

class LogEventHandler(FileSystemEventHandler):
    def __init__(self, log_file: Path, api_url: str):
        self.log_file = log_file
        self.api_url = api_url
        self.last_position = self.log_file.stat().st_size if self.log_file.exists() else 0

    def on_modified(self, event):
        if event.src_path == str(self.log_file):
            self.process_new_lines()

    def process_new_lines(self):
        try:
            with open(self.log_file, "r") as f:
                f.seek(self.last_position)
                lines = f.readlines()
                self.last_position = f.tell()
                
                for line in lines:
                    if line.strip():
                        self.send_to_api(line.strip())
        except Exception as e:
            logger.error(f"Error reading log file: {e}")

    def send_to_api(self, json_line: str):
        try:
            data = json.loads(json_line)
            # Use httpx to post to the local FastAPI ingestion endpoint
            # Since this runs in a thread/process, we use sync client or a separate loop
            with httpx.Client() as client:
                response = client.post(f"{self.api_url}/ingest/log", json=data)
                if response.status_code != 200:
                    logger.error(f"Failed to send log to API: {response.text}")
        except json.JSONDecodeError:
            logger.error(f"Malformed JSON in log: {json_line}")
        except Exception as e:
            logger.error(f"Error sending log to API: {e}")

def start_log_watcher(log_path: Path, api_url: str):
    """
    Starts the watchdog observer to monitor the session log.
    """
    event_handler = LogEventHandler(log_path, api_url)
    observer = Observer()
    observer.schedule(event_handler, str(log_path.parent), recursive=False)
    observer.start()
    logger.info(f"👀 Watching log file: {log_path}")
    return observer
