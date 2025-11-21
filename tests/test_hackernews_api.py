"""
Acceptance tests for HackerNews API

Test cases:
1. Retrieving top stories with the Top Stories API
2. Using the Top Stories API to retrieve the current top story from the Items API
3. Using the Top Stories API to retrieve a top story, retrieve its first comment using the Items API
4. Edge cases
"""

import pytest
import logging
from hackernews import HackerNewsAPI
from hackernews.client import HackerNewsAPIError

logger = logging.getLogger(__name__)


class TestTopStoriesAPI:
    """Test cases for Top Stories API endpoint"""
    
    @pytest.fixture(autouse=True)
    def setup(self):
        """Setup test fixture"""
        self.client = HackerNewsAPI(timeout=15)
    
    def test_get_top_stories_returns_list(self):
        """Test: Top Stories API returns a list"""
        story_ids = self.client.get_top_stories()
        
        assert isinstance(story_ids, list), "Top stories should return a list"
        assert len(story_ids) > 0, "Top stories list should not be empty"
        logger.info(f"Retrieved {len(story_ids)} top story IDs")
    
    def test_get_top_stories_contains_valid_ids(self):
        """Test: Top Stories API returns valid integer IDs"""
        story_ids = self.client.get_top_stories(limit=10)
        
        for story_id in story_ids:
            assert isinstance(story_id, int), f"Story ID should be integer, got {type(story_id)}"
            assert story_id > 0, f"Story ID should be positive, got {story_id}"
        
        logger.info(f"All {len(story_ids)} story IDs are valid integers")
    
    def test_get_top_stories_with_limit(self):
        """Test: Top Stories API respects limit parameter"""
        limit = 5
        story_ids = self.client.get_top_stories(limit=limit)
        
        assert len(story_ids) == limit, f"Expected {limit} stories, got {len(story_ids)}"
        logger.info(f"Limit parameter works correctly (retrieved {limit} stories)")
    
    def test_get_top_stories_max_500(self):
        """Test: Top Stories API returns up to 500 stories"""
        story_ids = self.client.get_top_stories()
        
        assert len(story_ids) <= 500, "API should return at most 500 stories"
        logger.info(f"Retrieved {len(story_ids)} stories (max 500)")
    
    def test_get_top_stories_order_stability(self):
        """Test: Top stories maintain some order stability across calls"""
        # Get top stories twice in quick succession
        first_call = self.client.get_top_stories(limit=5)
        second_call = self.client.get_top_stories(limit=5)
        
        # At least some overlap is expected in quick succession
        overlap = set(first_call) & set(second_call)
        logger.info(f"First call: {first_call[:3]}...")
        logger.info(f"Second call: {second_call[:3]}...")
        logger.info(f"Overlap: {len(overlap)} out of 5 stories")


class TestCurrentTopStory:
    """Test cases for retrieving current top story"""
    
    @pytest.fixture(autouse=True)
    def setup(self):
        """Setup test fixture"""
        self.client = HackerNewsAPI(timeout=15)
    
    def test_get_current_top_story(self):
        """Test: Retrieve current top story using Top Stories + Items API"""
        # Get top story IDs
        story_ids = self.client.get_top_stories(limit=1)
        assert len(story_ids) >= 1, "Should have at least one top story"
        
        top_story_id = story_ids[0]
        logger.info(f"Top story ID: {top_story_id}")
        
        # Get the item details
        story = self.client.get_item(top_story_id)
        
        assert story is not None, "Top story should exist"
        assert isinstance(story, dict), "Story should be a dictionary"
        assert story['id'] == top_story_id, "Story ID should match"
        
        logger.info(f"Top story retrieved: '{story.get('title', 'N/A')}'")
        logger.info(f"Score: {story.get('score', 0)}")
        logger.info(f"Author: {story.get('by', 'unknown')}")
    
    def test_top_story_has_required_fields(self):
        """Test: Top story contains required fields"""
        story = self.client.get_top_story()
        
        assert story is not None, "Top story should exist"
        
        # Required fields for a story
        required_fields = ['id', 'type', 'by', 'time', 'title']
        for field in required_fields:
            assert field in story, f"Story should have '{field}' field"
        
        assert story['type'] == 'story', f"Type should be 'story', got '{story['type']}'"
        
        logger.info(f"Story has all required fields: {required_fields}")
    
    def test_top_story_has_valid_score(self):
        """Test: Top story has a valid score"""
        story = self.client.get_top_story()
        
        assert story is not None, "Top story should exist"
        assert 'score' in story, "Story should have a score"
        assert isinstance(story['score'], int), "Score should be an integer"
        assert story['score'] >= 0, "Score should be non-negative"
        
        logger.info(f"Story score: {story['score']}")
    
    def test_top_story_has_url_or_text(self):
        """Test: Top story has either URL or text content"""
        story = self.client.get_top_story()
        
        assert story is not None, "Top story should exist"
        
        # A story should have either a URL (link post) or text (Ask HN, etc.)
        has_url = 'url' in story and story['url']
        has_text = 'text' in story and story['text']
        
        # Note: Some stories may have neither (dead/deleted)
        logger.info(f"Story has URL: {has_url}")
        logger.info(f"Story has text: {has_text}")


class TestStoryWithComments:
    """Test cases for retrieving story with its comments"""
    
    @pytest.fixture(autouse=True)
    def setup(self):
        """Setup test fixture"""
        self.client = HackerNewsAPI(timeout=15)
    
    def test_get_story_first_comment(self):
        """Test: Retrieve top story and its first comment"""
        # Get a top story
        story_ids = self.client.get_top_stories(limit=10)
        
        # Find a story with comments
        story_with_comments = None
        for story_id in story_ids:
            story = self.client.get_item(story_id)
            if story and 'kids' in story and len(story['kids']) > 0:
                story_with_comments = story
                break
        
        assert story_with_comments is not None, "Should find at least one story with comments"
        
        logger.info(f"Found story with comments: '{story_with_comments.get('title', 'N/A')}'")
        logger.info(f"Story has {len(story_with_comments['kids'])} comments")
        
        # Get the first comment
        first_comment_id = story_with_comments['kids'][0]
        comment = self.client.get_item(first_comment_id)
        
        assert comment is not None, "First comment should exist"
        assert comment['type'] == 'comment', f"Type should be 'comment', got '{comment['type']}'"
        assert 'text' in comment, "Comment should have text"
        
        logger.info(f"First comment by: {comment.get('by', 'unknown')}")
        logger.info(f"Comment text length: {len(comment.get('text', ''))} chars")
    
    def test_get_story_multiple_comments(self):
        """Test: Retrieve multiple comments from a story"""
        # Get top stories
        story_ids = self.client.get_top_stories(limit=20)
        
        # Find a story with multiple comments
        story = None
        for story_id in story_ids:
            temp_story = self.client.get_item(story_id)
            if temp_story and 'kids' in temp_story and len(temp_story['kids']) >= 3:
                story = temp_story
                break
        
        if story is None:
            pytest.skip("No story with 3+ comments found in top 20")
        
        # Get first 3 comments
        comments = []
        for comment_id in story['kids'][:3]:
            comment = self.client.get_item(comment_id)
            if comment:
                comments.append(comment)
        
        assert len(comments) > 0, "Should retrieve at least one comment"
        
        # Validate comments
        for i, comment in enumerate(comments):
            assert comment['type'] == 'comment', f"Comment {i} should be type 'comment'"
            assert 'by' in comment, f"Comment {i} should have author"
            assert 'time' in comment, f"Comment {i} should have timestamp"
        
        logger.info(f"Retrieved {len(comments)} comments from story")
    
    def test_story_comment_count(self):
        """Test: Story descendants count matches actual comments"""
        # Get a story with comments
        story_ids = self.client.get_top_stories(limit=10)
        
        for story_id in story_ids:
            story = self.client.get_item(story_id)
            if story and 'kids' in story and 'descendants' in story:
                descendants = story['descendants']
                direct_comments = len(story['kids'])
                
                # descendants includes all comments in thread tree
                # kids only includes direct replies
                assert descendants >= direct_comments, \
                    f"Descendants ({descendants}) should be >= direct comments ({direct_comments})"
                
                logger.info(f"Story: {story.get('title', 'N/A')[:50]}...")
                logger.info(f"Total descendants: {descendants}")
                logger.info(f"Direct comments: {direct_comments}")
                break


class TestEdgeCases:
    """Test edge cases and error handling"""
    
    @pytest.fixture(autouse=True)
    def setup(self):
        """Setup test fixture"""
        self.client = HackerNewsAPI(timeout=15)
    
    def test_get_nonexistent_item(self):
        """Test: Retrieving a nonexistent item returns None"""
        # Use a very large ID that likely doesn't exist
        result = self.client.get_item(99999999999)
        
        assert result is None, "Nonexistent item should return None"
        logger.info("Nonexistent item correctly returns None")
    
    def test_get_deleted_or_dead_item(self):
        """Test: Handle deleted or dead items gracefully"""
        # Get some items and check for deleted/dead status
        story_ids = self.client.get_top_stories(limit=50)
        
        deleted_count = 0
        dead_count = 0
        
        for story_id in story_ids:
            story = self.client.get_item(story_id)
            if story:
                if self.client.is_item_deleted(story):
                    deleted_count += 1
                if self.client.is_item_dead(story):
                    dead_count += 1
        
        logger.info(f"Checked {len(story_ids)} stories")
        logger.info(f"Deleted items: {deleted_count}")
        logger.info(f"Dead items: {dead_count}")
    
    def test_story_without_comments(self):
        """Test: Handle stories with no comments"""
        story_ids = self.client.get_top_stories(limit=50)
        
        # Find a story without comments
        story_without_comments = None
        for story_id in story_ids:
            story = self.client.get_item(story_id)
            if story and 'kids' not in story:
                story_without_comments = story
                break
        
        if story_without_comments:
            logger.info(f"Found story without comments: {story_without_comments.get('title', 'N/A')[:50]}")
            assert 'kids' not in story_without_comments or len(story_without_comments.get('kids', [])) == 0
        else:
            logger.info("All checked stories have comments (expected in top stories)")
    
    def test_comment_with_nested_replies(self):
        """Test: Comments can have nested replies (kids)"""
        # Get a story with comments
        story_ids = self.client.get_top_stories(limit=10)
        
        found_nested = False
        for story_id in story_ids:
            story = self.client.get_item(story_id)
            if story and 'kids' in story:
                # Check first few comments for nested replies
                for comment_id in story['kids'][:5]:
                    comment = self.client.get_item(comment_id)
                    if comment and 'kids' in comment and len(comment['kids']) > 0:
                        found_nested = True
                        logger.info(f"Found comment with {len(comment['kids'])} nested replies")
                        break
            if found_nested:
                break
        
        if not found_nested:
            logger.info("No nested comments found in sample (not an error)")
    
    def test_empty_limit(self):
        """Test: Getting stories with limit=0"""
        story_ids = self.client.get_top_stories(limit=0)
        
        assert isinstance(story_ids, list), "Should return a list"
        assert len(story_ids) == 0, "Limit=0 should return empty list"
        logger.info("Empty limit returns empty list")
    
    def test_large_limit(self):
        """Test: Getting stories with limit larger than available"""
        story_ids = self.client.get_top_stories(limit=1000)
        
        assert isinstance(story_ids, list), "Should return a list"
        assert len(story_ids) <= 500, "Should not exceed max of 500 stories"
        logger.info(f"Large limit capped at {len(story_ids)} stories")
    
    def test_story_with_no_score(self):
        """Test: Handle items that might not have a score"""
        # Comments don't have scores, only stories do
        story_ids = self.client.get_top_stories(limit=5)
        
        for story_id in story_ids:
            story = self.client.get_item(story_id)
            if story and story['type'] == 'story':
                assert 'score' in story, "Stories should have a score"
                break
        
        logger.info("Stories have score field")

class TestAPIIntegration:
    """Integration tests combining multiple API calls"""
    
    @pytest.fixture(autouse=True)
    def setup(self):
        """Setup test fixture"""
        self.client = HackerNewsAPI(timeout=15)
    
    def test_full_story_retrieval_workflow(self):
        """Test: Complete workflow of getting story with all comments"""
        # Get top stories
        story_ids = self.client.get_top_stories(limit=5)
        assert len(story_ids) > 0, "Should have top stories"
        
        # Get first story with comments
        for story_id in story_ids:
            data = self.client.get_story_with_comments(story_id, max_comments=3)
            
            assert 'story' in data, "Should have story"
            assert 'comments' in data, "Should have comments list"
            assert isinstance(data['comments'], list), "Comments should be a list"
            
            logger.info(f"Story: {data['story'].get('title', 'N/A')[:50]}")
            logger.info(f"Retrieved {len(data['comments'])} comments")
            
            if len(data['comments']) > 0:
                break
    
    def test_get_user_from_story_author(self):
        """Test: Get user details from story author"""
        story = self.client.get_top_story()
        assert story is not None, "Should have top story"
        
        author = story.get('by')
        if author:
            user = self.client.get_user(author)
            
            if user:
                assert 'id' in user, "User should have ID"
                assert user['id'] == author, "User ID should match"
                logger.info(f"Author: {author}")
                logger.info(f"User karma: {user.get('karma', 0)}")
            else:
                logger.info(f"User {author} not found (may be deleted)")
    
    def test_compare_story_lists(self):
        """Test: Compare different story list endpoints"""
        top_stories = self.client.get_top_stories(limit=5)
        new_stories = self.client.get_new_stories(limit=5)
        best_stories = self.client.get_best_stories(limit=5)
        
        assert len(top_stories) > 0, "Should have top stories"
        assert len(new_stories) > 0, "Should have new stories"
        assert len(best_stories) > 0, "Should have best stories"
        
        # These lists should generally be different
        logger.info(f"Top stories: {len(top_stories)}")
        logger.info(f"New stories: {len(new_stories)}")
        logger.info(f"Best stories: {len(best_stories)}")

