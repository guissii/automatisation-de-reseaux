import requests
from requests.auth import HTTPBasicAuth
import json
import urllib3

urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

# URL de base du sandbox
BASE_URL = "https://devnetsandboxiosxec9k.cisco.com/restconf/data"

USERNAME = "maha.fadil"
PASSWORD = "6op-EUMe-13d61"

HEADERS = {
    "Accept": "application/yang-data+json",
    "Content-Type": "application/yang-data+json"
}


def get_request(url):
    try:
        response = requests.get(
            url,
            headers=HEADERS,
            auth=HTTPBasicAuth(USERNAME, PASSWORD),
            verify=False,
            timeout=50
        )

        if response.status_code == 200:
            try:
                return response.json()
            except Exception:
                return response.text
        else:
            print(f"❌ GET failed: {response.status_code}")
            print(response.text)
            return None

    except Exception as e:
        print(f"❌ Exception GET: {e}")
        return None


def post_request(url, data):
    try:
        response = requests.post(
            url,
            headers=HEADERS,
            auth=HTTPBasicAuth(USERNAME, PASSWORD),
            data=json.dumps(data),
            verify=False,
            timeout=50
        )

        if response.status_code in [200, 201, 204]:
            try:
                return response.json()
            except Exception:
                return response.text if response.text else "✅ Création réussie"
        else:
            print(f"❌ POST failed: {response.status_code}")
            print(response.text)
            return None

    except Exception as e:
        print(f"❌ Exception POST: {e}")
        return None


def put_request(url, data):
    try:
        response = requests.put(
            url,
            headers=HEADERS,
            auth=HTTPBasicAuth(USERNAME, PASSWORD),
            data=json.dumps(data),
            verify=False,
            timeout=50
        )

        if response.status_code in [200, 204]:
            try:
                return response.json()
            except Exception:
                return response.text if response.text else "✅ Modification réussie"
        else:
            print(f"❌ PUT failed: {response.status_code}")
            print(response.text)
            return None

    except Exception as e:
        print(f"❌ Exception PUT: {e}")
        return None


def delete_request(url):
    try:
        response = requests.delete(
            url,
            headers=HEADERS,
            auth=HTTPBasicAuth(USERNAME, PASSWORD),
            verify=False,
            timeout=20
        )

        print(f"Status DELETE: {response.status_code}")

        if response.status_code in [200, 204]:
            try:
                return response.json()
            except Exception:
                return response.text if response.text else "✅ Suppression réussie"

        else:
            print(f"❌ DELETE failed: {response.status_code}")
            print(response.text)
            return None

    except requests.exceptions.ConnectionError:
        print("❌ Impossible de joindre le switch.")
        return None

    except requests.exceptions.Timeout:
        print("❌ Le switch met trop de temps à répondre.")
        return None

    except Exception as e:
        print(f"❌ Exception DELETE: {e}")
        return None
if __name__ == "__main__":
    import requests
    from requests.auth import HTTPBasicAuth

    try:
        r = requests.get(
            "https://devnetsandboxiosxec9k.cisco.com",
            auth=HTTPBasicAuth(USERNAME, PASSWORD),
            verify=False,
            timeout=50
        )
        print("Status host:", r.status_code)
        print(r.text[:300])
    except Exception as e:
        print("Erreur host:", e)
if __name__ == "__main__":
    test_url = f"{BASE_URL}/Cisco-IOS-XE-native:native/vlan"
    print("Test URL :", test_url)
    print(get_request(test_url))