import re
import time
from urllib.parse import urljoin
import requests

START_URL = "https://url24.link/AtomSporTV"
OUTPUT_FILE = "atom.m3u"

GREEN = "\033[92m"
RESET = "\033[0m"

headers = {
    "Accept": "*/*",
    "Accept-Encoding": "gzip, deflate",
    "Accept-Language": "tr-TR,tr;q=0.8",
    "Connection": "keep-alive",
    "User-Agent": (
        "Mozilla/5.0 (Linux; Android 10; K) AppleWebKit/537.36 "
        "(KHTML, like Gecko) Chrome/138.0.0.0 Mobile Safari/537.36"
    ),
    "Referer": "https://url24.link/",
}


def get_base_domain():
    """Ana domain'i bulur."""
    try:
        response = requests.get(
            START_URL, headers=headers, allow_redirects=False, timeout=10
        )

        if "location" in response.headers:
            location1 = response.headers["location"]
            response2 = requests.get(
                location1, headers=headers, allow_redirects=False, timeout=10
            )

            if "location" in response2.headers:
                base_domain = response2.headers["location"].strip().rstrip("/")
                print(f"Ana Domain: {base_domain}")
                return base_domain

        return "https://www.atomsportv480.top"

    except Exception as e:
        print(f"Domain hatası: {e}")
        return "https://www.atomsportv512.top"


def get_channel_m3u8(channel_id, base_domain):
    """Kanal ID'si için m3u8 bağlantısını alır."""
    try:
        matches_url = f"{base_domain}/matches?id={channel_id}"
        response = requests.get(matches_url, headers=headers, timeout=10)
        html = response.text

        fetch_match = re.search(r'fetch\(\s*["\'](.*?)["\']', html)
        if not fetch_match:
            return None

        raw_fetch = fetch_match.group(1).strip()
        fetch_url = urljoin(base_domain + "/", raw_fetch)
        if not fetch_url.endswith(channel_id):
            fetch_url = fetch_url + channel_id

        custom_headers = headers.copy()
        custom_headers["Origin"] = base_domain
        custom_headers["Referer"] = base_domain

        response2 = requests.get(fetch_url, headers=custom_headers, timeout=10)
        fetch_data = response2.text

        m3u8_match = re.search(r'"deismackanal"\s*:\s*"(.*?)"', fetch_data)
        if m3u8_match:
            return m3u8_match.group(1).replace("\\", "")

        m3u8_match = re.search(
            r'"(?:stream|url|source)"\s*:\s*"(.*?\.m3u8[^"]*)"', fetch_data
        )
        if m3u8_match:
            return m3u8_match.group(1).replace("\\", "")

        return None

    except Exception:
        return None


def get_all_possible_channels():
    """TV kanal listesini oluşturur."""
    tv_channels = [
        ("bein-sports-1", "BEIN SPORTS 1"),
        ("bein-sports-2", "BEIN SPORTS 2"),
        ("bein-sports-3", "BEIN SPORTS 3"),
        ("bein-sports-4", "BEIN SPORTS 4"),
        ("bein-sports-5", "BEIN SPORTS 5"),
        ("bein-sports-max-1", "BEIN SPORTS MAX 1"),
        ("bein-sports-max-2", "BEIN SPORTS MAX 2"),
        ("s-sport", "S SPORT"),
        ("s-sport-2", "S SPORT 2"),
        ("tivibu-spor-1", "TİVİBU SPOR 1"),
        ("tivibu-spor-2", "TİVİBU SPOR 2"),
        ("tivibu-spor-3", "TİVİBU SPOR 3"),
        ("trt-spor", "TRT SPOR"),
        ("trt-yildiz", "TRT YILDIZ"),
        ("trt1", "TRT 1"),
        ("a-spor", "A SPOR"),
    ]

    return [
        {"id": cid, "name": name, "group": "Atom Spor"}
        for cid, name in tv_channels
    ]


def test_channels(channels, base_domain):
    """Kanalları kontrol eder ve çalışanları döndürür."""
    print(f"\n{len(channels)} kanal test ediliyor...")
    working_channels = []

    for i, channel in enumerate(channels):
        channel_id = channel["id"]
        channel_name = channel["name"]

        print(f"{i+1:2d}. {channel_name}...", end=" ", flush=True)
        m3u8_url = get_channel_m3u8(channel_id, base_domain)

        if m3u8_url:
            print(f"{GREEN}✓{RESET}")
            channel["url"] = m3u8_url
            working_channels.append(channel)
        else:
            print("✗")

        time.sleep(0.3)

    return working_channels


def create_m3u(working_channels, base_domain):
    """atom.m3u dosyasını yazar."""
    with open(OUTPUT_FILE, "w", encoding="utf-8") as f:
        f.write("#EXTM3U\n")

        for channel in working_channels:
            channel_id = channel["id"]
            channel_name = channel["name"]
            m3u8_url = channel["url"]

            f.write(
                f'#EXTINF:-1 tvg-id="{channel_id}" tvg-name="{channel_name}" '
                f'group-title="{channel["group"]}",{channel_name}\n'
            )
            f.write(f"#EXTVLCOPT:http-referrer={base_domain}\n")
            f.write(f'#EXTVLCOPT:http-user-agent={headers["User-Agent"]}\n')
            f.write(m3u8_url + "\n")

    print(f"\n{GREEN}[✓] M3U dosyası oluşturuldu: {OUTPUT_FILE}{RESET}")
    print(f"Toplam {len(working_channels)} çalışan kanal eklendi.")


def main():
    print(f"{GREEN}AtomSporTV M3U Oluşturucu{RESET}")
    print("=" * 60)

    base_domain = get_base_domain()
    all_channels = get_all_possible_channels()
    working_channels = test_channels(all_channels, base_domain)

    if not working_channels:
        print("\nHiç çalışan kanal bulunamadı; mevcut M3U korunuyor.")
        return

    create_m3u(working_channels, base_domain)


if __name__ == "__main__":
    main()
