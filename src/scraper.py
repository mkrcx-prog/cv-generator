import time
import sqlite3
import shutil
import glob
from pathlib import Path
from selenium import webdriver
from selenium.webdriver.firefox.options import Options
from selenium.webdriver.firefox.service import Service

_FIREFOX_SNAP_PROFILE = Path.home() / "snap/firefox/common/.mozilla/firefox"
_FIREFOX_PROFILE = Path.home() / ".mozilla/firefox"


def _firefox_binary() -> str:
    snaps = sorted(glob.glob("/snap/firefox/*/usr/lib/firefox/firefox"))
    if snaps:
        return snaps[-1]
    for path in ["/usr/lib/firefox/firefox", "/usr/bin/firefox-esr"]:
        if Path(path).exists():
            return path
    raise RuntimeError("Firefox introuvable.")


def _default_profile_path() -> Path:
    for base in [_FIREFOX_SNAP_PROFILE, _FIREFOX_PROFILE]:
        ini = base / "profiles.ini"
        if ini.exists():
            for line in ini.read_text().splitlines():
                if line.startswith("Path="):
                    return base / line.split("=", 1)[1].strip()
    raise RuntimeError("Profil Firefox introuvable.")


def _extract_linkedin_cookies() -> list[dict]:
    """Lit les cookies LinkedIn depuis le profil Firefox existant."""
    profile = _default_profile_path()
    src = profile / "cookies.sqlite"
    tmp = Path("/tmp/cv_cookies.sqlite")
    shutil.copy(src, tmp)

    conn = sqlite3.connect(tmp)
    rows = conn.execute(
        "SELECT name, value, host, path, isSecure, isHttpOnly "
        "FROM moz_cookies WHERE host LIKE '%linkedin%'"
    ).fetchall()
    conn.close()

    return [
        {
            "name": r[0],
            "value": r[1],
            "domain": r[2],
            "path": r[3],
            "secure": bool(r[4]),
            "httpOnly": bool(r[5]),
        }
        for r in rows
    ]


def _make_driver(headless: bool = True) -> webdriver.Firefox:
    opts = Options()
    opts.binary_location = _firefox_binary()
    opts.set_preference("dom.webdriver.enabled", False)
    opts.set_preference("useAutomationExtension", False)
    if headless:
        opts.add_argument("--headless")
    return webdriver.Firefox(options=opts, service=Service())


def _inject_cookies(driver: webdriver.Firefox, cookies: list[dict]) -> None:
    driver.get("https://www.linkedin.com")
    time.sleep(1)
    for cookie in cookies:
        try:
            driver.add_cookie(cookie)
        except Exception:
            pass


def login_linkedin() -> None:
    """Vérifie que les cookies LinkedIn sont accessibles dans le profil Firefox."""
    cookies = _extract_linkedin_cookies()
    if cookies:
        print(f"{len(cookies)} cookies LinkedIn trouvés dans votre profil Firefox.")
        print("Connexion automatique activée — aucune saisie requise.")
    else:
        print("Aucun cookie LinkedIn trouvé.")
        print("Connectez-vous à LinkedIn dans Firefox, puis relancez cette commande.")


def _page_text(driver: webdriver.Firefox) -> str:
    return driver.find_element("tag name", "body").text


def get_profile_text(profile_url: str) -> str:
    """Récupère le texte brut de toutes les sections du profil LinkedIn."""
    url = profile_url.rstrip("/")
    sections = ["", "/details/experience", "/details/education", "/details/skills"]
    cookies = _extract_linkedin_cookies()
    parts = []

    driver = _make_driver(headless=True)
    try:
        _inject_cookies(driver, cookies)

        for section in sections:
            driver.get(f"{url}{section}")
            time.sleep(3)

            if "authwall" in driver.current_url or "/login" in driver.current_url:
                raise RuntimeError(
                    "Session LinkedIn expirée. Reconnectez-vous à LinkedIn dans Firefox."
                )

            label = section or "Profil principal"
            parts.append(f"=== {label} ===\n{_page_text(driver)}")
    finally:
        driver.quit()

    return "\n\n".join(parts)


def get_job_text(url: str) -> str:
    """Récupère le texte brut d'une offre d'emploi."""
    cookies = _extract_linkedin_cookies()
    driver = _make_driver(headless=True)
    try:
        _inject_cookies(driver, cookies)
        driver.get(url)
        time.sleep(3)
        text = _page_text(driver)
    finally:
        driver.quit()
    return text
