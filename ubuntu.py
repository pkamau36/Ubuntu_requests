import os
import requests
from urllib.parse import urlparse
import uuid
import hashlib

def get_filename_from_url(url):
    """Extract a filename from URL or generate one."""
    parsed_url = urlparse(url)
    filename = os.path.basename(parsed_url.path)
    if not filename or "." not in filename:  # If URL has no filename
        filename = f"image_{uuid.uuid4().hex}.jpg"
    return filename

def hash_content(content):
    """Generate a SHA256 hash of the content."""
    return hashlib.sha256(content).hexdigest()

def fetch_images():
    # Prompt user for multiple URLs
    print("Enter image URLs (one per line). Press Enter on a blank line to finish:")
    urls = []
    while True:
        line = input().strip()
        if not line:
            break
        urls.append(line)

    if not urls:
        print("⚠️ No URLs provided. Exiting.")
        return

    # Directory for fetched images
    save_dir = "Fetched_Images"
    os.makedirs(save_dir, exist_ok=True)

    seen_hashes = set()  # Track downloaded content hashes

    for url in urls:
        print(f"\n🌍 Fetching: {url}")
        try:
            response = requests.get(url, timeout=10, stream=True)
            response.raise_for_status()

            # --- HTTP header checks ---
            content_type = response.headers.get("Content-Type", "").lower()
            if not content_type.startswith("image/"):
                print(f"❌ Skipped: Content-Type {content_type} is not an image.")
                continue

            content_length = response.headers.get("Content-Length")
            if content_length and int(content_length) > 20 * 1024 * 1024:  # >20MB
                print("❌ Skipped: File too large (>20MB).")
                continue

            # Download image content
            content = response.content
            content_hash = hash_content(content)

            # Check for duplicates
            if content_hash in seen_hashes:
                print("⚠️ Skipped duplicate image.")
                continue

            seen_hashes.add(content_hash)

            # Save image
            filename = get_filename_from_url(url)
            save_path = os.path.join(save_dir, filename)
            with open(save_path, "wb") as f:
                f.write(content)

            print(f"✅ Saved: {save_path}")

        except requests.exceptions.HTTPError as e:
            print(f"❌ HTTP error: {e}")
        except requests.exceptions.ConnectionError:
            print("❌ Connection error. Check your network.")
        except requests.exceptions.Timeout:
            print("❌ Request timed out.")
        except Exception as e:
            print(f"❌ Unexpected error: {e}")

if __name__ == "__main__":
    fetch_images()
