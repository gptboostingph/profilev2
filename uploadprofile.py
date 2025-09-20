import requests
import os
import random
import time

# ────────────── COLORS ────────────── #
orange = "\033[38;5;208m"
purple = "\033[1;35m"
green = "\033[1;32m"
RESET = "\033[0m"
# Softer, darker colors
GREEN   = "\033[32m"   # normal green
RED     = "\033[31m"   # normal red
YELLOW  = "\033[33m"   # darker yellow (not neon)
RESET   = "\033[0m"

def user_agentv1():
    """Generates a random realistic User-Agent for desktop or mobile (Android/iOS)."""

    if random.choice([True, False]):  # 50% chance mobile
        # ─────────── Mobile ─────────── #
        android_versions = ["8.1.0", "9", "10", "11", "12", "13", "14"]
        ios_versions = ["14_0", "15_0", "16_0", "17_0", "17_5"]
        
        if random.choice([True, False]):  # Android (Chrome)
            chrome_major = random.randint(100, 124)
            chrome_minor = random.randint(0, 5)
            build = random.randint(4000, 5999)
            patch = random.randint(40, 150)
            android_version = random.choice(android_versions)
            return (
                f"Mozilla/5.0 (Linux; Android {android_version}; Mobile) "
                f"AppleWebKit/537.36 (KHTML, like Gecko) "
                f"Chrome/{chrome_major}.{chrome_minor}.{build}.{patch} "
                f"Mobile Safari/537.36"
            )
        else:  # iOS (Safari)
            ios_version = random.choice(ios_versions)
            webkit_version = random.randint(600, 999)
            safari_version = random.randint(14, 17)
            return (
                f"Mozilla/5.0 (iPhone; CPU iPhone OS {ios_version.replace('_', '_')} like Mac OS X) "
                f"AppleWebKit/{webkit_version}.1.15 (KHTML, like Gecko) "
                f"Version/{safari_version}.0 Mobile/15E148 Safari/{webkit_version}.1"
            )
    else:
        # ─────────── Desktop ─────────── #
        chrome_major = random.randint(100, 124)
        chrome_minor = random.randint(0, 5)
        build = random.randint(4000, 5999)
        patch = random.randint(40, 150)
        webkit_version = 537  # Chrome desktop mostly uses 537.36
        windows_version = random.choice(["8.1", "10.0", "11.0"])
        return (
            f"Mozilla/5.0 (Windows NT {windows_version}; Win64; x64) "
            f"AppleWebKit/{webkit_version}.36 (KHTML, like Gecko) "
            f"Chrome/{chrome_major}.{chrome_minor}.{build}.{patch} "
            f"Safari/{webkit_version}.36"
        )
# ────────────── PROFILE UPLOAD ────────────── #
def upload_user_profile_pic(user_access_token, folder_path, user_agent=None):
    try:
        files_in_folder = [f for f in os.listdir(folder_path) if os.path.isfile(os.path.join(folder_path, f))]
        if not files_in_folder:
            return {'error': "No files found in folder"}

        chosen_file = random.choice(files_in_folder)
        file_path = os.path.join(folder_path, chosen_file)

        with open(file_path, 'rb') as file:
            files = {'source': file}
            data = {'access_token': user_access_token}
            headers = {}
            if user_agent:
                headers['User-Agent'] = user_agent

            url = 'https://graph.facebook.com/me/picture'
            response = requests.post(url, files=files, data=data, headers=headers)
            response.raise_for_status()

            try:
                result = response.json()
            except:
                result = response.text

        os.remove(file_path)
        return {"success": True, "file": chosen_file, "result": result}

    except Exception as e:
        return {"success": False, "error": str(e)}

# ────────────── COVER UPLOAD ────────────── #
def upload_cover_photo(user_access_token, folder_path, user_agent=None):
    try:
        files_in_folder = [f for f in os.listdir(folder_path) if os.path.isfile(os.path.join(folder_path, f))]
        if not files_in_folder:
            return {'success': False, 'error': "No files found in folder"}

        chosen_file = random.choice(files_in_folder)
        file_path = os.path.join(folder_path, chosen_file)

        with open(file_path, 'rb') as file:
            files = {'source': file}
            data = {
                'access_token': user_access_token,
                'no_story': 'true'
            }
            headers = {}
            if user_agent:
                headers['User-Agent'] = user_agent

            # Step 1: Upload photo
            url = "https://graph.facebook.com/me/photos"
            response = requests.post(url, files=files, data=data, headers=headers)
            response.raise_for_status()
            result = response.json()

        if "id" not in result:
            return {"success": False, "error": "Upload failed", "details": result}

        photo_id = result["id"]

        # Step 2: Set as cover
        cover_url = "https://graph.facebook.com/me"
        payload = {
            "cover": photo_id,
            "offset_y": 0,
            "access_token": user_access_token
        }
        cover_res = requests.post(cover_url, data=payload, headers=headers)
        cover_res.raise_for_status()
        return {"success": True, "file": chosen_file, "result": cover_res.json()}

    except Exception as e:
        return {"success": False, "error": str(e)}

# ────────────── TOKEN PARSER ────────────── #
def parse_token_line(line):
    parts = line.strip().split("|")
    if len(parts) < 3:  # malformed
        return None, None, None, None, None, None

    uid = parts[0]
    pw = parts[1] if len(parts) >= 2 else ""
    token = parts[2] if len(parts) >= 3 else ""
    old_session = parts[3] if len(parts) >= 4 else ""
    old_machine = parts[4] if len(parts) >= 5 else ""
    user_agent = user_agentv1()  # generate fresh if not included
    return uid, pw, token, old_session, old_machine, user_agent


# ────────────── MAIN ────────────── #
TOKEN_FILE = r"/sdcard/boostphere/no_profile.txt"
FOLDER_PATH = r"/sdcard/Pictures/Female"

if __name__ == "__main__":
    with open(TOKEN_FILE, 'r', encoding='utf-8') as f:
        token_lines = [line.strip() for line in f if line.strip()]

    for line in token_lines:
        uid, pw, access_token, old_session, old_machine, user_agent = parse_token_line(line)
        if not access_token:
            continue

        # Randomly pick: profile or cover
        action = random.choice(["profile"])  # or ["profile", "cover"]

        if action == "profile":
            result = upload_user_profile_pic(access_token, FOLDER_PATH, user_agent)
            if result.get("success"):
                print(f"{GREEN}✅ Success upload profile ---> {YELLOW}{uid}{RESET}")
            else:
                print(f"{RED}❌ Failed upload profile ---> {YELLOW}{uid}{RESET}")

        else:
            result = upload_cover_photo(access_token, FOLDER_PATH, user_agent)
            if result.get("success"):
                print(f"{GREEN}✅ Success upload cover ---> {YELLOW}{uid}{RESET}")
            else:
                print(f"{RED}❌ Failed upload cover ---> {YELLOW}{uid}{RESET}")

        time.sleep(random.uniform(2, 5))
