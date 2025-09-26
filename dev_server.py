#!/usr/bin/env python3
"""
Development server with auto-reload functionality.
This script provides enhanced auto-reload capabilities for the FastAPI application.
"""

import os
import sys
import subprocess
import time
import signal
from pathlib import Path
from watchdog.observers import Observer
from watchdog.events import FileSystemEventHandler

class CodeChangeHandler(FileSystemEventHandler):
    """Handle file system events for auto-reload."""
    
    def __init__(self, restart_callback):
        self.restart_callback = restart_callback
        self.last_restart = 0
        self.restart_delay = 1.0  # Minimum delay between restarts
    
    def on_modified(self, event):
        if event.is_directory:
            return
        
        # Only restart for Python files
        if not event.src_path.endswith('.py'):
            return
        
        # Avoid rapid restarts
        current_time = time.time()
        if current_time - self.last_restart < self.restart_delay:
            return
        
        print(f"\n🔄 File changed: {event.src_path}")
        self.last_restart = current_time
        self.restart_callback()

class DevServer:
    """Development server with auto-reload."""
    
    def __init__(self):
        self.process = None
        self.observer = None
        self.running = False
        
    def start_server(self):
        """Start the FastAPI server."""
        if self.process:
            self.stop_server()
        
        print("🚀 Starting FastAPI server...")
        cmd = [
            "uvicorn", 
            "backend.app.main:app", 
            "--reload", 
            "--host", "0.0.0.0", 
            "--port", "8000",
            "--log-level", "info"
        ]
        
        self.process = subprocess.Popen(
            cmd,
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            universal_newlines=True,
            bufsize=1
        )
        
        # Start a thread to monitor server output
        import threading
        def monitor_output():
            for line in iter(self.process.stdout.readline, ''):
                print(f"[SERVER] {line.rstrip()}")
        
        threading.Thread(target=monitor_output, daemon=True).start()
        
    def stop_server(self):
        """Stop the FastAPI server."""
        if self.process:
            print("🛑 Stopping server...")
            self.process.terminate()
            try:
                self.process.wait(timeout=5)
            except subprocess.TimeoutExpired:
                self.process.kill()
            self.process = None
    
    def restart_server(self):
        """Restart the FastAPI server."""
        print("🔄 Restarting server...")
        self.stop_server()
        time.sleep(0.5)  # Brief pause
        self.start_server()
    
    def start_file_watcher(self):
        """Start file system watcher."""
        print("👀 Starting file watcher...")
        
        # Watch the backend directory
        watch_path = Path("backend")
        if not watch_path.exists():
            print(f"❌ Watch path {watch_path} does not exist!")
            return
        
        event_handler = CodeChangeHandler(self.restart_server)
        self.observer = Observer()
        self.observer.schedule(event_handler, str(watch_path), recursive=True)
        self.observer.start()
        
        print(f"📁 Watching: {watch_path.absolute()}")
    
    def stop_file_watcher(self):
        """Stop file system watcher."""
        if self.observer:
            self.observer.stop()
            self.observer.join()
            self.observer = None
    
    def run(self):
        """Run the development server."""
        self.running = True
        
        # Handle Ctrl+C gracefully
        def signal_handler(signum, frame):
            print("\n🛑 Shutting down...")
            self.running = False
            self.stop_server()
            self.stop_file_watcher()
            sys.exit(0)
        
        signal.signal(signal.SIGINT, signal_handler)
        signal.signal(signal.SIGTERM, signal_handler)
        
        try:
            # Start server
            self.start_server()
            
            # Start file watcher
            self.start_file_watcher()
            
            print("\n✅ Development server running!")
            print("🌐 Server: http://localhost:8000")
            print("📚 API docs: http://localhost:8000/docs")
            print("🔄 Auto-reload: Enabled")
            print("👀 File watching: Enabled")
            print("\nPress Ctrl+C to stop")
            
            # Keep running
            while self.running:
                time.sleep(1)
                
        except KeyboardInterrupt:
            pass
        finally:
            self.stop_server()
            self.stop_file_watcher()

if __name__ == "__main__":
    server = DevServer()
    server.run()

