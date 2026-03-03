# login.py
from src.auth.token_manager import TokenManager
from src.config import cfg
import webbrowser

tm = TokenManager(
    client_id=cfg.ACC_CLIENT_ID,
    client_secret=cfg.ACC_CLIENT_SECRET,
    scopes=cfg.ACC_SCOPES,
    callback_url=cfg.APS_CALLBACK_URL,
    cache_path=cfg.USER_TOKEN_CACHE_FILE,
)

url = tm.get_authorize_url()
webbrowser.open(url)
print("Login completed in browser. After redirect, paste code and exchange manually if needed.")