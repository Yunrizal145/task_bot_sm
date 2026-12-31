"""
Instagram Automation dengan Instagrapi Library
Library Python khusus untuk Instagram, lebih reliable dari browser automation
"""
import json
import os
from instagrapi import Client
from instagrapi.exceptions import LoginRequired, ChallengeRequired
from datetime import datetime

class InstagramInstagrapi:
    """Instagram automation dengan instagrapi library"""
    
    def __init__(self, username: str, password: str):
        self.username = username
        self.password = password
        self.client = Client()
        self.session_file = f"instagram_session_{username}.json"
        
    def login(self) -> bool:
        """Login ke Instagram"""
        try:
            print(f"\n[INFO] Attempting login for {self.username}...")
            
            # Try loading session first
            if os.path.exists(self.session_file):
                try:
                    print(f"[INFO] Loading existing session from {self.session_file}...")
                    self.client.load_settings(self.session_file)
                    self.client.login(self.username, self.password)
                    print(f"[OK] Session loaded successfully!")
                    return True
                except Exception as e:
                    print(f"[WARN] Session loading failed: {e}")
                    print(f"[INFO] Attempting fresh login...")
            
            # Fresh login
            self.client.login(self.username, self.password)
            
            # Save session
            self.client.dump_settings(self.session_file)
            print(f"[OK] Login successful! Session saved to {self.session_file}")
            return True
            
        except ChallengeRequired as e:
            print(f"[ERR] Challenge required (2FA or verification)")
            print(f"[INFO] Instagram requires additional verification.")
            print(f"[INFO] Please verify your account via app/email first.")
            return False
        except LoginRequired as e:
            print(f"[ERR] Login failed: {e}")
            return False
        except Exception as e:
            print(f"[ERR] Unexpected error during login: {e}")
            import traceback
            traceback.print_exc()
            return False
    
    def get_profile_info(self):
        """Get user profile info"""
        try:
            print(f"\n[INFO] Fetching profile info for {self.username}...")
            user_id = self.client.user_id_from_username(self.username)
            user_info = self.client.user_info(user_id)
            
            profile = {
                "user_id": str(user_info.pk),
                "username": user_info.username,
                "full_name": user_info.full_name,
                "followers": user_info.follower_count,
                "following": user_info.following_count,
                "posts": user_info.media_count,
                "biography": user_info.biography[:100] if user_info.biography else "",
                "timestamp": datetime.now().isoformat()
            }
            
            print(f"[OK] Profile Info:")
            print(f"     User ID: {profile['user_id']}")
            print(f"     Username: @{profile['username']}")
            print(f"     Full Name: {profile['full_name']}")
            print(f"     Followers: {profile['followers']}")
            print(f"     Following: {profile['following']}")
            print(f"     Posts: {profile['posts']}")
            
            return profile
            
        except Exception as e:
            print(f"[ERR] Failed to get profile info: {e}")
            return {}
    
    def like_post(self, media_id_or_url: str) -> bool:
        """Like a post by media ID or URL"""
        try:
            print(f"\n[INFO] Liking post: {media_id_or_url}")
            
            # Extract media ID from URL if needed
            if "instagram.com" in media_id_or_url:
                media_id = self.client.media_pk_from_url(media_id_or_url)
            else:
                media_id = media_id_or_url
            
            result = self.client.media_like(media_id)
            print(f"[OK] Post liked successfully! Media ID: {media_id}")
            return True
            
        except Exception as e:
            print(f"[ERR] Failed to like post: {e}")
            return False
    
    def follow_user(self, username: str) -> bool:
        """Follow a user"""
        try:
            print(f"\n[INFO] Following user: @{username}")
            user_id = self.client.user_id_from_username(username)
            result = self.client.user_follow(user_id)
            print(f"[OK] Successfully followed @{username} (ID: {user_id})")
            return True
            
        except Exception as e:
            print(f"[ERR] Failed to follow user: {e}")
            return False
    
    def comment_post(self, media_id_or_url: str, text: str) -> bool:
        """Comment on a post"""
        try:
            print(f"\n[INFO] Commenting on post: {media_id_or_url}")
            
            # Extract media ID from URL if needed
            if "instagram.com" in media_id_or_url:
                media_id = self.client.media_pk_from_url(media_id_or_url)
            else:
                media_id = media_id_or_url
            
            result = self.client.media_comment(media_id, text)
            print(f"[OK] Comment posted successfully!")
            return True
            
        except Exception as e:
            print(f"[ERR] Failed to comment: {e}")
            return False
    
    def get_user_medias(self, username: str, count: int = 10):
        """Get recent posts from a user"""
        try:
            print(f"\n[INFO] Fetching {count} recent posts from @{username}...")
            user_id = self.client.user_id_from_username(username)
            medias = self.client.user_medias(user_id, count)
            
            posts = []
            for media in medias:
                post = {
                    "media_id": str(media.pk),
                    "url": f"https://www.instagram.com/p/{media.code}/",
                    "caption": media.caption_text[:100] if media.caption_text else "",
                    "likes": media.like_count,
                    "comments": media.comment_count,
                    "timestamp": str(media.taken_at)
                }
                posts.append(post)
            
            print(f"[OK] Found {len(posts)} posts")
            return posts
            
        except Exception as e:
            print(f"[ERR] Failed to get user medias: {e}")
            return []
    
    def logout(self):
        """Logout (not really needed with instagrapi)"""
        print(f"[INFO] Logged out")


def test_instagram_instagrapi():
    """Test Instagram automation with Instagrapi"""
    
    # Load credentials
    if not os.path.exists("config.json"):
        print("[ERR] config.json not found")
        return
    
    with open("config.json") as f:
        config = json.load(f)
    
    ig_username = config.get("instagram", {}).get("username")
    ig_password = config.get("instagram", {}).get("password")
    
    if not ig_username or not ig_password:
        print("[ERR] Instagram credentials not found in config.json")
        return
    
    print("=" * 70)
    print("INSTAGRAM AUTOMATION TEST - Instagrapi Library")
    print("=" * 70)
    print(f"Username: {ig_username}")
    print(f"Method: Instagrapi (Instagram Private API)")
    print("=" * 70)
    
    # Initialize
    ig = InstagramInstagrapi(
        username=ig_username,
        password=ig_password
    )
    
    try:
        # Test 1: Login
        print("\n[TEST 1] Login to Instagram...")
        if ig.login():
            print("[PASS] Login successful")
        else:
            print("[FAIL] Login failed - stopping tests")
            return
        
        # Test 2: Get profile info
        print("\n[TEST 2] Get profile information...")
        profile = ig.get_profile_info()
        if profile:
            print(f"[PASS] Profile loaded")
        else:
            print("[WARN] Could not load profile info")
        
        # Test 3: Get recent posts
        print("\n[TEST 3] Get recent posts from your account...")
        try:
            posts = ig.get_user_medias(ig_username, count=5)
            if posts:
                print(f"[PASS] Found {len(posts)} recent posts:")
                for i, post in enumerate(posts[:3], 1):
                    print(f"     {i}. {post['url']} (Likes: {post['likes']}, Comments: {post['comments']})")
            else:
                print("[INFO] No posts found or account is private")
        except Exception as e:
            print(f"[WARN] Could not fetch posts: {e}")
        
        print("\n" + "=" * 70)
        print("INSTAGRAM AUTOMATION TEST COMPLETE")
        print("=" * 70)
        print("\n[NOTE] Instagrapi menggunakan Instagram Private API")
        print("[NOTE] Lebih stabil dibanding browser automation")
        print("[NOTE] Session disimpan untuk login lebih cepat di masa depan")
        
    except Exception as e:
        print(f"[ERR] Test failed: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    test_instagram_instagrapi()
