import json
from http.server import HTTPServer, BaseHTTPRequestHandler
from urllib.parse import urljoin
import sys
import os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from agents.code_review.agent import review_code
from agents.spec_guardian.agent import check_spec_compliance


class WebhookHandler(BaseHTTPRequestHandler):
    """Handle GitHub webhook events for PR creation/push."""
    
    def do_POST(self):
        content_length = int(self.headers.get('Content-Length', 0))
        body = self.rfile.read(content_length).decode('utf-8')
        
        try:
            event_data = json.loads(body)
        except json.JSONDecodeError:
            self.send_response(400)
            self.end_headers()
            return
        
        event_type = self.headers.get('X-GitHub-Event', '')
        
        if event_type == 'pull_request':
            self.handle_pr_event(event_data)
        elif event_type == 'push':
            self.handle_push_event(event_data)
        
        self.send_response(200)
        self.send_header('Content-type', 'application/json')
        self.end_headers()
        self.wfile.write(b'{"status": "received"}')
    
    def handle_pr_event(self, event_data: dict):
        """Handle pull request events."""
        action = event_data.get('action')
        
        if action not in ['opened', 'synchronize']:
            return
        
        pr = event_data.get('pull_request', {})
        pr_number = pr.get('number')
        diff = pr.get('diff_url')
        
        print(f"[PR #{pr_number}] Running Code Review Agent...")
        
    def handle_push_event(self, event_data: dict):
        """Handle push events."""
        ref = event_data.get('ref', '')
        if not ref.startswith('refs/heads/'):
            return
        
        branch = ref.replace('refs/heads/', '')
        commits = event_data.get('commits', [])
        
        print(f"[{branch}] Processing {len(commits)} commit(s)...")


def start_webhook_server(port: int = 5000):
    """Start webhook server."""
    server = HTTPServer(('localhost', port), WebhookHandler)
    print(f"Webhook server listening on port {port}")
    server.serve_forever()


if __name__ == '__main__':
    port = int(os.getenv('WEBHOOK_PORT', '5000'))
    start_webhook_server(port)
