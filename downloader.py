
import argparse
import base64
import binascii
import plistlib
import re
import requests
import sys

API_URL = "https://www.boomlings.com/database/downloadGJLevel22.php"
SECRET = "Wmfd2893gb7"


def decode_description(description):
    if not description:
        return ""

    normalized = description.replace("-", "+").replace("_", "/")
    normalized += "=" * (-len(normalized) % 4)

    try:
        return base64.b64decode(
            normalized,
            altchars=b"-_",
            validate=True
        ).decode("utf-8")
    except (binascii.Error, UnicodeDecodeError):
        return description


def download_level(level_id):
    print(f"Downloading level {level_id}...")

    payload = {
        "levelID": level_id,
        "secret": SECRET,
        "gameVersion": 22,
        "binaryVersion": 51,
        "gdw": 0
    }

    headers = {
        "User-Agent": ""
    }

    try:
        response = requests.post(
            API_URL,
            data=payload,
            headers=headers,
            timeout=30
        )
        response.raise_for_status()

    except requests.RequestException as error:
        print(f"Request failed: {error}")
        return False

    raw_data = response.text.strip()

    if not raw_data or raw_data == "-1":
        print("Level not found or server rejected the request.")
        return False

    # Parse the server's key:value response.
    fields = raw_data.split(":")
    level_data = {}

    for i in range(0, len(fields) - 1, 2):
        key = fields[i]

        # The final response may contain hashes after the level data.
        if not key.isdigit():
            break

        level_data[key] = fields[i + 1]

    if "4" not in level_data or "2" not in level_data:
        print("Could not extract level information.")
        return False

    name = level_data["2"]
    description = decode_description(level_data.get("3", ""))
    compressed_data = level_data["4"]

    # Build the Geometry Dash GMD property list.
    gmd = {
        "kCEK": 4,
        "k2": name,
        "k3": description,
        "k4": compressed_data,
        "k5": "Player",
        "k21": 2,
        "k50": 35
    }

    # Generate a safe filename.
    safe_name = re.sub(r'[<>:"/\\|?*\x00-\x1f]', "_", name)
    safe_name = safe_name.strip(" .") or "Level"
    filename = f"{safe_name}_{level_id}.gmd"

    try:
        with open(filename, "wb") as file:
            plistlib.dump(
                gmd,
                file,
                fmt=plistlib.FMT_XML,
                sort_keys=False
            )

        print(f"Successfully downloaded: {filename}")

    except OSError as error:
        print(f"Could not save file: {error}")
        return False

    return True


def main(argv=None):
    parser = argparse.ArgumentParser(
        description="Download Geometry Dash levels as GMD files."
    )
    parser.add_argument(
        "level_id",
        nargs="?",
        help="Geometry Dash level ID"
    )

    args = parser.parse_args(argv)

    if args.level_id:
        level_id = args.level_id.strip()
    else:
        try:
            level_id = input("Enter level ID: ").strip()
        except EOFError:
            parser.print_usage()
            return 1

    if not level_id.isdigit():
        print("Invalid level ID.")
        return 1

    return 0 if download_level(level_id) else 1


if __name__ == "__main__":
    sys.exit(main())