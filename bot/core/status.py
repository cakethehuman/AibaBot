import requests

from bot.core.config import settings


def get_status(timeout: int = 10):
    try:
        with requests.Session() as session:
            response_text = session.get(settings.HTTPS_TEXT_REQ, timeout=timeout)
            response_text.raise_for_status()
            data = response_text.json()

            response_image = session.get(settings.IMAGE_TEXT_REQ, timeout=timeout)
            response_image.raise_for_status()
            image = response_image.content

        return data, image
    except requests.exceptions.HTTPError as e:
        print(f"HTTP error occurred: {e}")
    except requests.exceptions.SSLError as e:
        print(f"HTTPS/SSL certificate error: {e}")
    except requests.exceptions.RequestException as e:
        print(f"Request error occurred: {e}")

    return None, None

