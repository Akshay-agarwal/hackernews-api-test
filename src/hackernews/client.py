"""
HackerNews API Client

This module provides a Python client for interacting with the HackerNews API.
Official API documentation: https://github.com/HackerNews/API

Author : Akshay Agarwal
"""

import logging
from typing import List, Optional, Dict, Any
import requests
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry

logger = logging.getLogger(__name__)


class HackerNewsAPIError(Exception):
    """Base exception for HackerNews API errors"""
    pass


class HackerNewsAPI:
    """
    Client for HackerNews Firebase API.
    
    Base URL: https://hacker-news.firebaseio.com/v0/
    
    Available endpoints:
    - /topstories.json - Get list of top story IDs
    - /newstories.json - Get list of new story IDs  
    - /beststories.json - Get list of best story IDs
    - /askstories.json - Get list of Ask HN story IDs
    - /showstories.json - Get list of Show HN story IDs
    - /jobstories.json - Get list of job story IDs
    - /item/{id}.json - Get specific item (story, comment, poll, etc.)
    - /user/{id}.json - Get user details
    - /maxitem.json - Get current largest item ID
    - /updates.json - Get recently changed items and profiles
    """
    
    BASE_URL = "https://hacker-news.firebaseio.com/v0"
    
    def __init__(self, timeout: int = 10, max_retries: int = 3):
        """
        Initialize the HackerNews API client.
        
        Args:
            timeout: Request timeout in seconds (default: 10)
            max_retries: Maximum number of retries for failed requests (default: 3)
        """
        self.timeout = timeout
        self.session = self._create_session(max_retries)
        logger.info(f"Initialized HackerNewsAPI client with timeout={timeout}s")
    
    def _create_session(self, max_retries: int) -> requests.Session:
        """
        Create a requests session with retry strategy.
        
        Args:
            max_retries: Maximum number of retries
            
        Returns:
            Configured requests.Session object
        """
        session = requests.Session()
        
        # Configure retry strategy
        retry_strategy = Retry(
            total=max_retries,
            backoff_factor=1,
            status_forcelist=[429, 500, 502, 503, 504],
            allowed_methods=["GET"]
        )
        
        adapter = HTTPAdapter(max_retries=retry_strategy)
        session.mount("http://", adapter)
        session.mount("https://", adapter)
        
        return session
    
    def _make_request(self, endpoint: str) -> Any:
        """
        Make a GET request to the API.
        
        Args:
            endpoint: API endpoint path (e.g., "/topstories.json")
            
        Returns:
            JSON response data
            
        Raises:
            HackerNewsAPIError: If the request fails
        """
        url = f"{self.BASE_URL}{endpoint}"
        
        try:
            logger.debug(f"Making GET request to: {url}")
            response = self.session.get(url, timeout=self.timeout)
            response.raise_for_status()
            
            data = response.json()
            logger.debug(f"Successfully retrieved data from: {url}")
            return data
            
        except requests.exceptions.Timeout as e:
            error_msg = f"Request timeout after {self.timeout}s: {url}"
            logger.error(error_msg)
            raise HackerNewsAPIError(error_msg) from e
            
        except requests.exceptions.HTTPError as e:
            error_msg = f"HTTP error {e.response.status_code}: {url}"
            logger.error(error_msg)
            raise HackerNewsAPIError(error_msg) from e
            
        except requests.exceptions.RequestException as e:
            error_msg = f"Request failed: {url} - {str(e)}"
            logger.error(error_msg)
            raise HackerNewsAPIError(error_msg) from e
            
        except ValueError as e:
            error_msg = f"Invalid JSON response from: {url}"
            logger.error(error_msg)
            raise HackerNewsAPIError(error_msg) from e
    
    def get_top_stories(self, limit: Optional[int] = None) -> List[int]:
        """
        Get list of top story IDs.
        
        Returns up to 500 top stories in ranked order.
        
        Args:
            limit: Optional limit on number of IDs to return
            
        Returns:
            List of story IDs
            
        Example:
            >>> client = HackerNewsAPI()
            >>> story_ids = client.get_top_stories(limit=10)
            >>> print(len(story_ids))
            10
        """
        story_ids = self._make_request("/topstories.json")
        
        if not isinstance(story_ids, list):
            raise HackerNewsAPIError("Expected list of story IDs")
        
        if limit is not None:
            story_ids = story_ids[:limit]
        
        logger.info(f"Retrieved {len(story_ids)} top story IDs")
        return story_ids
    
    def get_new_stories(self, limit: Optional[int] = None) -> List[int]:
        """Get list of new story IDs (up to 500)."""
        story_ids = self._make_request("/newstories.json")
        if limit:
            story_ids = story_ids[:limit]
        return story_ids
    
    def get_best_stories(self, limit: Optional[int] = None) -> List[int]:
        """Get list of best story IDs (up to 500)."""
        story_ids = self._make_request("/beststories.json")
        if limit:
            story_ids = story_ids[:limit]
        return story_ids
    
    def get_item(self, item_id: int) -> Optional[Dict[str, Any]]:
        """
        Get a specific item (story, comment, poll, etc.) by ID.
        
        Args:
            item_id: The item ID
            
        Returns:
            Item dict or None if item doesn't exist
            
        Item structure:
        {
            "id": int,
            "type": str,  # "story", "comment", "poll", "pollopt", "job"
            "by": str,    # username of author
            "time": int,  # Unix timestamp
            "text": str,  # HTML content (for comments)
            "kids": List[int],  # IDs of comments
            "url": str,   # URL (for stories)
            "score": int, # Story score
            "title": str, # Story title
            "descendants": int,  # Total comment count
            ...
        }
        
        Example:
            >>> client = HackerNewsAPI()
            >>> item = client.get_item(8863)
            >>> print(item['title'])
            'My YC app: Dropbox - Throw away your USB drive'
        """
        try:
            item = self._make_request(f"/item/{item_id}.json")
            
            if item is None:
                logger.warning(f"Item {item_id} does not exist")
                return None
            
            if not isinstance(item, dict):
                raise HackerNewsAPIError(f"Expected dict for item {item_id}")
            
            logger.debug(f"Retrieved item {item_id} (type: {item.get('type', 'unknown')})")
            return item
            
        except HackerNewsAPIError:
            # Item might not exist, return None
            logger.warning(f"Failed to retrieve item {item_id}")
            return None
    
    def get_user(self, username: str) -> Optional[Dict[str, Any]]:
        """
        Get user details by username.
        
        Args:
            username: The username
            
        Returns:
            User dict or None if user doesn't exist
        """
        try:
            user = self._make_request(f"/user/{username}.json")
            return user
        except HackerNewsAPIError:
            logger.warning(f"User {username} not found")
            return None
    
    def get_max_item_id(self) -> int:
        """
        Get the current largest item ID.
        
        Returns:
            The max item ID
        """
        max_id = self._make_request("/maxitem.json")
        return int(max_id)
    
    def get_updates(self) -> Dict[str, List[int]]:
        """
        Get recently changed items and profiles.
        
        Returns:
            Dict with 'items' and 'profiles' keys
        """
        return self._make_request("/updates.json")
    
    def get_story_with_comments(self, story_id: int, max_comments: Optional[int] = None) -> Dict[str, Any]:
        """
        Get a story along with its comments.
        
        Args:
            story_id: The story ID
            max_comments: Optional limit on number of comments to fetch
            
        Returns:
            Dict with 'story' and 'comments' keys
            
        Example:
            >>> client = HackerNewsAPI()
            >>> data = client.get_story_with_comments(8863, max_comments=5)
            >>> print(data['story']['title'])
            >>> print(len(data['comments']))
        """
        story = self.get_item(story_id)
        
        if story is None:
            raise HackerNewsAPIError(f"Story {story_id} not found")
        
        if story.get('type') != 'story':
            raise HackerNewsAPIError(f"Item {story_id} is not a story (type: {story.get('type')})")
        
        comments = []
        comment_ids = story.get('kids', [])
        
        if comment_ids:
            if max_comments:
                comment_ids = comment_ids[:max_comments]
            
            for comment_id in comment_ids:
                comment = self.get_item(comment_id)
                if comment:
                    comments.append(comment)
        
        logger.info(f"Retrieved story {story_id} with {len(comments)} comments")
        
        return {
            'story': story,
            'comments': comments
        }
    
    def get_top_story(self) -> Optional[Dict[str, Any]]:
        """
        Get the current #1 top story.
        
        Returns:
            The top story dict or None if no stories available
            
        Example:
            >>> client = HackerNewsAPI()
            >>> story = client.get_top_story()
            >>> print(f"Top story: {story['title']}")
            >>> print(f"Score: {story['score']}")
        """
        story_ids = self.get_top_stories(limit=1)
        
        if not story_ids:
            logger.warning("No top stories available")
            return None
        
        top_story_id = story_ids[0]
        story = self.get_item(top_story_id)
        
        if story:
            logger.info(f"Current top story: {story.get('title', 'N/A')} (ID: {top_story_id})")
        
        return story
    
    def is_item_deleted(self, item: Dict[str, Any]) -> bool:
        """
        Check if an item is deleted.
        
        Args:
            item: The item dict
            
        Returns:
            True if item is deleted
        """
        return item.get('deleted', False)
    
    def is_item_dead(self, item: Dict[str, Any]) -> bool:
        """
        Check if an item is dead (killed by moderators).
        
        Args:
            item: The item dict
            
        Returns:
            True if item is dead
        """
        return item.get('dead', False)

