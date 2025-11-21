# HackerNews API Test Suite

Comprehensive acceptance test suite for the [HackerNews Firebase API](https://github.com/HackerNews/API).

#  Overview

This project automates acceptance testing of the HackerNews public API, covering:
- Top Stories API retrieval
- Current top story retrieval via Items API
- Story comment retrieval
- Edge cases and error handling
- Integration workflows

## Project Structure

```
hackernews-api-test/
├── src/
│   └── hackernews/
│       ├── __init__.py
│       └── client.py          # HackerNews API client
├── tests/
│   ├── __init__.py
│   └── test_hackernews_api.py # Test cases
├── reports/                    # Test reports (generated)
├── pytest.ini                  # Pytest configuration
├── requirements.txt            # Python dependencies
└── README.md                   # This file
```

## Requirements

- Python 3.8 or higher
- Internet connection (tests connect to live HackerNews API)

## Setup

### 1. Clone or Navigate to Project

```bash
cd /hackernews-api-test
```

### 2. Create Virtual Environment (Recommended)

```bash
python3 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```


### Run All Tests

```bash
pytest
or 
python3 -m pytest tests/test_hackernews_api.py
```


### Run Specific Test Class

```bash
# Test top stories only
pytest tests/test_hackernews_api.py::TestTopStoriesAPI -v

# Test current top story
pytest tests/test_hackernews_api.py::TestCurrentTopStory -v

# Test story with comments
pytest tests/test_hackernews_api.py::TestStoryWithComments -v

# Test edge cases
pytest tests/test_hackernews_api.py::TestEdgeCases -v
```

### Run Specific Test

```bash
pytest tests/test_hackernews_api.py::TestTopStoriesAPI::test_get_top_stories_returns_list -v
```
## What Was Easy

1. **API Design** - HackerNews API is well-documented and predictable
2. **Test Structure** - pytest makes test organization natural
3. **Happy Path Testing** - Basic cases work reliably

## What Was Hard

1. **Content Variability** - Top stories change frequently, tests must be resilient
2. **Edge Case Discovery** - Finding stories without comments, deleted items, etc.
3. **Nested Comments** - Recursive comment structures needed careful handling

## What Was Interesting
# 
1. **Real-World Testing** - 
   - One of the first companies that i have interviewed with have asked me to do a real world project to test my skils rather than 
   asking a random coding question was the most interesting part of this challenge.
2. Testing live API shows real challenges:
   - Network variability
   - Data inconsistency
   - Rate limiting considerations
   - Deleted/dead content
2. **Test Resilience** - Building tests that don't break when data changes
3. **Item Types** - HN has stories, comments, polls, jobs - interesting variety

## Bugs

1. The HackerNews API's descendants count excludes deleted/dead comments, but the kids array still includes them. This creates an inconsistency where:
   descendants = 3 (only counting valid comments)
   kids.length = 4 (including deleted/dead comments)