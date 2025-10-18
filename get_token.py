import sys
sys.path.append('/home/musashi/gemini_mcp_search_emploi')
from auth import get_valid_token

token = get_valid_token()
if token:
    print(token)
else:
    print("Failed to get token", file=sys.stderr)
    sys.exit(1)
