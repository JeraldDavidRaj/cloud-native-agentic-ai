
import httpx


def fetch_public_data(post_id: int):

    # Validate the requested post ID
    if not isinstance(post_id, int) or not 1 <= post_id <= 100:
        return {
            "success": False,
            "message": "Post ID must be between 1 and 100."
        }

    # Use a fixed, trusted public API endpoint
    url = f"https://jsonplaceholder.typicode.com/posts/{post_id}"

    try:
        response = httpx.get(
            url,
            timeout=10.0
        )

        response.raise_for_status()

        data = response.json()

        return {
            "success": True,
            "post_id": data["id"],
            "title": data["title"],
            "body": data["body"]
        }

    except httpx.TimeoutException:
        return {
            "success": False,
            "message": "The public API request timed out."
        }

    except httpx.HTTPError as error:
        return {
            "success": False,
            "message": f"API request failed: {error}"
        }
