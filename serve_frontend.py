"""
Wrapper around Python's built-in HTTP server.
Prints a Ctrl+Clickable URL in the terminal before serving.
Usage: python serve_frontend.py
"""
import sys
sys.stdout.reconfigure(encoding='utf-8', errors='replace')
import http.server
import socketserver
import os

HOST = "localhost"
PORT = 8080
DIRECTORY = "frontend_shiva"

print("\n" + "=" * 50)
print("  >> Frontend Dev Server is running!")
print("=" * 50)
print(f"  Frontend     : http://{HOST}:{PORT}")
print(f"  Backend API  : http://127.0.0.1:8000")
print(f"  API Docs     : http://127.0.0.1:8000/docs")
print("=" * 50 + "\n")

os.chdir(DIRECTORY)

Handler = http.server.SimpleHTTPRequestHandler

with socketserver.TCPServer((HOST, PORT), Handler) as httpd:
    httpd.serve_forever()
