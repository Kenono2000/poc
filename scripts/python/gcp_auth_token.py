import http.server
import json
import os
import socketserver
import urllib.parse
import urllib.request
import webbrowser
from pathlib import Path


def _load_env(env_path: Path) -> None:
    """Load key=value pairs from a .env file into os.environ if not already set."""
    if not env_path.is_file():
        return
    for raw_line in env_path.read_text(encoding='utf-8').splitlines():
        line = raw_line.strip()
        if not line or line.startswith('#') or '=' not in line:
            continue
        key, value = line.split('=', 1)
        key = key.strip()
        value = value.strip().strip('"').strip("'")
        os.environ.setdefault(key, value)


_load_env(Path(__file__).resolve().parents[2] / '.env')

CLIENT_ID = os.environ['GCP_CLIENT_ID']
CLIENT_SECRET = os.environ['GCP_CLIENT_SECRET']
SCOPE = 'https://www.googleapis.com/auth/userinfo.email'

# Google endpoint addresses
AUTH_URL = 'https://accounts.google.com/o/oauth2/v2/auth'
TOKEN_URL = 'https://oauth2.googleapis.com/token'

def find_free_port(start_port=8501, max_port=8520):
    """Find a free port starting from start_port."""
    import socket
    for port in range(start_port, max_port + 1):
        try:
            with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
                s.bind(('', port))
                return port
        except OSError:
            continue
    raise RuntimeError(f"No free port found in range {start_port}-{max_port}")

class OAuthHandler(http.server.BaseHTTPRequestHandler):
    def do_GET(self):
        """Handle the callback request sent by Google"""
        query = urllib.parse.urlparse(self.path).query
        params = urllib.parse.parse_qs(query)
        
        if 'code' in params:
            auth_code = params['code'][0]
            print(f'\n[OK] Authorization code obtained: {auth_code}')
            
            # Send success page to browser
            self.send_response(200)
            self.send_header('Content-type', 'text/html; charset=utf-8')
            self.end_headers()
            self.wfile.write(b'<html><body><h1>Authorization successful!</h1><p>You can close this window and return to the terminal.</p></body></html>')
            
            # Exchange for token
            self.exchange_code_for_token(auth_code)
            self.server.done = True
        elif 'error' in params:
            error = params['error'][0]
            print(f'\n[ERROR] Authorization failed: {error}')
            self.send_response(400)
            self.send_header('Content-type', 'text/html; charset=utf-8')
            self.end_headers()
            self.wfile.write(f'Authorization failed: {error}'.encode('utf-8'))
            self.server.done = True
        else:
            # Ignore unrelated requests (e.g. /favicon.ico)
            self.send_response(404)
            self.end_headers()
    
    def exchange_code_for_token(self, code):
        """Exchange authorization code for access token"""
        # Use the redirect_uri that was used for authorization
        redirect_uri = self.server.redirect_uri
        data = urllib.parse.urlencode({
            'code': code,
            'client_id': CLIENT_ID,
            'client_secret': CLIENT_SECRET,
            'redirect_uri': redirect_uri,
            'grant_type': 'authorization_code'
        }).encode('utf-8')
        
        req = urllib.request.Request(TOKEN_URL, data=data, method='POST')
        req.add_header('Content-Type', 'application/x-www-form-urlencoded')
        
        try:
            with urllib.request.urlopen(req) as response:
                token_data = json.loads(response.read().decode())
                print('\n[OK] Token obtained successfully!')
                if 'id_token' in token_data:
                    print(f"ID Token: {token_data.get('id_token')}")
                print(f"Access Token: {token_data.get('access_token')}")
                if 'refresh_token' in token_data:
                    print(f"Refresh Token: {token_data.get('refresh_token')}")
        except urllib.error.HTTPError as e:
            print(f'\n[ERROR] Token exchange failed: {e.read().decode()}')
    
    def log_message(self, format, *args):
        # Suppress default logs to keep the terminal clean
        pass

def main():
    # 1. Find a free port for OAuth callback
    port = find_free_port()
    REDIRECT_URI = f'http://localhost:{port}'
    
    # 2. Build the authorization URL
    params = {
        'client_id': CLIENT_ID,
        'redirect_uri': REDIRECT_URI,
        'response_type': 'code',
        'scope': SCOPE,
        'access_type': 'offline', # Request refresh_token
        'prompt': 'consent' # Force consent to ensure refresh_token is returned
    }
    auth_url = f"{AUTH_URL}?{urllib.parse.urlencode(params)}"
    
    # 3. Start the local server to listen for callbacks
    with socketserver.TCPServer(("", port), OAuthHandler) as httpd:
        httpd.redirect_uri = REDIRECT_URI
        httpd.done = False
        print(f'[INFO] Listening on port {port}, waiting for Google callback...')
        print(f'[INFO] If the browser does not open automatically, please manually visit:\n{auth_url}\n')
        
        # 4. Automatically open the browser for authorization
        webbrowser.open(auth_url)
        
        # 5. Wait until Google's OAuth callback (code or error) is received
        while not httpd.done:
            httpd.handle_request()

if __name__ == '__main__':
    main()