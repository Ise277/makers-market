"""Third-party Reddit helper and view tests without live network dependency."""

from unittest.mock import Mock, patch

import requests
from django.test import TestCase

from marketplace.functions.reddit import RedditFeedError, get_reddit_posts


class RedditHelperTests(TestCase):
    def payload(self):
        return {
            "data": {
                "children": [
                    {
                        "data": {
                            "title": "Understanding Django migrations",
                            "author": "django_reader",
                            "permalink": "/r/django/comments/abc123/migrations/",
                            "url": "https://example.com/ignored-for-permalink",
                        }
                    }
                ]
            }
        }

    @patch("marketplace.functions.reddit.requests.get")
    def test_helper_fetches_and_parses_posts(self, mock_get):
        response = Mock()
        response.json.return_value = self.payload()
        response.raise_for_status.return_value = None
        mock_get.return_value = response

        posts = get_reddit_posts("django", limit=5)

        self.assertEqual(len(posts), 1)
        self.assertEqual(posts[0]["title"], "Understanding Django migrations")
        self.assertEqual(posts[0]["author"], "django_reader")
        self.assertEqual(
            posts[0]["url"],
            "https://www.reddit.com/r/django/comments/abc123/migrations/",
        )
        args, kwargs = mock_get.call_args
        self.assertEqual(args[0], "https://www.reddit.com/r/django/.json")
        self.assertIn("MakersMarket/2.0", kwargs["headers"]["User-Agent"])
        self.assertEqual(kwargs["params"]["limit"], 5)
        self.assertEqual(kwargs["timeout"], (3.05, 8))

    @patch("marketplace.functions.reddit.requests.get")
    def test_network_timeout_raises_safe_integration_error(self, mock_get):
        mock_get.side_effect = requests.Timeout("private upstream details")
        with self.assertRaises(RedditFeedError):
            get_reddit_posts()

    @patch("marketplace.functions.reddit.requests.get")
    def test_http_error_raises_safe_integration_error(self, mock_get):
        response = Mock()
        response.raise_for_status.side_effect = requests.HTTPError("503")
        mock_get.return_value = response
        with self.assertRaises(RedditFeedError):
            get_reddit_posts()

    @patch("marketplace.functions.reddit.requests.get")
    def test_invalid_json_raises_safe_integration_error(self, mock_get):
        response = Mock()
        response.raise_for_status.return_value = None
        response.json.side_effect = ValueError("Not JSON")
        mock_get.return_value = response
        with self.assertRaises(RedditFeedError):
            get_reddit_posts()

    @patch("marketplace.functions.reddit.requests.get")
    def test_unexpected_payload_raises_safe_integration_error(self, mock_get):
        response = Mock()
        response.raise_for_status.return_value = None
        response.json.return_value = {"unexpected": []}
        mock_get.return_value = response
        with self.assertRaises(RedditFeedError):
            get_reddit_posts()

    @patch("marketplace.functions.reddit.requests.get")
    def test_invalid_subreddit_is_rejected_before_request(self, mock_get):
        with self.assertRaises(ValueError):
            get_reddit_posts("../admin")
        mock_get.assert_not_called()

    def test_invalid_limit_is_rejected(self):
        with self.assertRaises(ValueError):
            get_reddit_posts(limit=0)


class RedditViewTests(TestCase):
    @patch("marketplace.views.get_reddit_posts")
    def test_feed_view_displays_title_author_and_original_link(self, mock_posts):
        mock_posts.return_value = [
            {
                "title": "A useful Django discussion",
                "author": "community_member",
                "url": "https://www.reddit.com/r/django/comments/example/",
            }
        ]
        response = self.client.get("/reddit/")
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "A useful Django discussion")
        self.assertContains(response, "u/community_member")
        self.assertContains(
            response,
            "https://www.reddit.com/r/django/comments/example/",
        )
        self.assertContains(response, 'target="_blank"')
        self.assertContains(response, 'rel="noopener noreferrer"')
        mock_posts.assert_called_once_with("django", limit=8)

    @patch("marketplace.views.logger.warning")
    @patch("marketplace.views.get_reddit_posts")
    def test_feed_failure_shows_safe_error_state(self, mock_posts, mock_warning):
        mock_posts.side_effect = RedditFeedError("sensitive upstream response")
        response = self.client.get("/reddit/")
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "The community feed is taking a break.")
        self.assertContains(response, "Please try again later.")
        self.assertNotContains(response, "sensitive upstream response")
        mock_warning.assert_called_once()

    @patch("marketplace.views.get_reddit_posts")
    def test_empty_successful_feed_has_empty_state(self, mock_posts):
        mock_posts.return_value = []
        response = self.client.get("/reddit/")
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "No discussions returned.")

    def test_feed_rejects_post_requests(self):
        response = self.client.post("/reddit/")
        self.assertEqual(response.status_code, 405)
