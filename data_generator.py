import random
from datetime import datetime, timedelta

USERNAMES = [
    "alex_vibes", "priya_codes", "marco_lens", "zoe_writes", "dev_ninja",
    "luna_art", "kai_travels", "sara_fitness", "tom_music", "nadia_chef",
    "ryan_tech", "mia_fashion", "leo_sports", "emma_reads", "jake_games",
    "sofia_design", "noah_builds", "ava_creates", "liam_shoots", "chloe_eats",
    "ethan_runs", "olivia_draws", "mason_codes", "isabella_blogs", "lucas_films"
]

CATEGORIES = ["Tech", "Lifestyle", "Food", "Travel", "Fitness", "Art", "Music", "Gaming", "Fashion", "Education"]

HASHTAGS_POOL = [
    "python", "webdev", "ai", "machinelearning", "travel", "foodie",
    "fitness", "art", "music", "gaming", "fashion", "education",
    "coding", "design", "photography", "motivation", "health", "tech",
    "startup", "innovation", "lifestyle", "nature", "sports", "books",
    "deeplearning", "datascience", "ux", "branding", "vlog", "streetfood",
    "yoga", "meditation", "productivity", "creator", "viral", "trending"
]

POST_TEMPLATES = [
    "Just finished building a {topic} project! Feeling amazing 🚀 The journey was tough but totally worth it.",
    "Today's {topic} session was absolutely incredible 💪 Pushed my limits and loved every second.",
    "Sharing my thoughts on {topic} — what do you think? 🤔 Drop your opinions below!",
    "Can't believe how far {topic} has come in 2024 🔥 The future is looking bright.",
    "My top 5 tips for mastering {topic} — thread below 👇 Save this for later!",
    "Exploring the world of {topic} one step at a time 🌍 Every day is a new adventure.",
    "New {topic} content dropping soon! Stay tuned 🎯 You won't want to miss this.",
    "Why {topic} is changing everything we know 💡 A deep dive into what's next.",
    "Behind the scenes of my {topic} journey ✨ Real talk, no filters.",
    "Hot take: {topic} is the future and here's why 📈 Change my mind.",
    "Just hit a major milestone in my {topic} career 🎉 Grateful for this community!",
    "The {topic} community never fails to inspire me 🌟 You all are amazing.",
    "Tried something completely new in {topic} today 🧪 Results were surprising!",
    "If you're serious about {topic}, you need to read this 📚 Game changer.",
    "Late night {topic} grind hits different ☕ Who else is up building?",
    "Unpopular opinion about {topic} that nobody talks about 👀 Let's discuss.",
    "My {topic} setup tour — everything I use daily 🛠️ Links in bio!",
    "From zero to hero in {topic} — my 6-month transformation 💫",
    "The best {topic} resources I've found this year 📌 Bookmarking this thread.",
    "Real talk: {topic} is harder than it looks but 100% worth it 🙏",
]

COMMENT_TEMPLATES = [
    "This is so inspiring! 🙌", "Great post, keep it up!", "Love this content 💛",
    "Totally agree with you!", "This helped me a lot, thanks!", "Amazing work as always!",
    "Can you share more about this?", "Following for more! 🔥", "This is exactly what I needed.",
    "Wow, didn't know that!", "Bookmarked! 📌", "You're killing it! 💪",
    "This changed my perspective completely 🤯", "Sharing this with my team!",
    "Been waiting for this content 👏", "You always deliver quality 🌟",
    "This deserves way more attention!", "Tag someone who needs to see this 👇",
    "Came for the content, stayed for the community ❤️", "Drop more like this please!",
]

def random_date(start_days_ago=365):
    return datetime.now() - timedelta(
        days=random.randint(0, start_days_ago),
        hours=random.randint(0, 23),
        minutes=random.randint(0, 59)
    )

def generate_users():
    users = []
    for i, username in enumerate(USERNAMES, 1):
        users.append({
            "id": i,
            "username": username,
            "email": f"{username}@socialverse.com",
            "bio": f"Passionate about {random.choice(CATEGORIES).lower()} and life 🌟",
            "followers": random.randint(1000, 250000),
            "following": random.randint(100, 5000),
            "joined_at": random_date(900).strftime("%Y-%m-%d %H:%M:%S"),
        })
    return users

def generate_posts(users):
    posts = []
    post_id = 1
    for user in users:
        num_posts = random.randint(8, 20)
        for _ in range(num_posts):
            category = random.choice(CATEGORIES)
            topic = category.lower()
            content = random.choice(POST_TEMPLATES).format(topic=topic)
            tags = random.sample(HASHTAGS_POOL, random.randint(3, 7))
            posts.append({
                "id": post_id,
                "user_id": user["id"],
                "content": content,
                "category": category,
                "hashtags": ",".join(tags),
                "image_url": f"https://picsum.photos/seed/{post_id}/400/300",
                "created_at": random_date(365).strftime("%Y-%m-%d %H:%M:%S"),
            })
            post_id += 1
    return posts

def generate_likes(posts, users):
    likes = []
    like_id = 1
    user_ids = [u["id"] for u in users]
    for post in posts:
        num_likes = random.randint(10, min(len(users) * 8, random.randint(50, 800)))
        sampled = random.choices(user_ids, k=min(num_likes, 200))
        seen = set()
        for uid in sampled:
            if uid not in seen:
                seen.add(uid)
                likes.append({
                    "id": like_id,
                    "post_id": post["id"],
                    "user_id": uid,
                    "created_at": random_date(365).strftime("%Y-%m-%d %H:%M:%S"),
                })
                like_id += 1
    return likes

def generate_comments(posts, users):
    comments = []
    comment_id = 1
    user_ids = [u["id"] for u in users]
    for post in posts:
        num_comments = random.randint(5, random.randint(20, 120))
        for _ in range(num_comments):
            comments.append({
                "id": comment_id,
                "post_id": post["id"],
                "user_id": random.choice(user_ids),
                "content": random.choice(COMMENT_TEMPLATES),
                "created_at": random_date(365).strftime("%Y-%m-%d %H:%M:%S"),
            })
            comment_id += 1
    return comments

def generate_shares(posts, users):
    shares = []
    share_id = 1
    user_ids = [u["id"] for u in users]
    for post in posts:
        num_shares = random.randint(2, random.randint(15, 200))
        for _ in range(num_shares):
            shares.append({
                "id": share_id,
                "post_id": post["id"],
                "user_id": random.choice(user_ids),
                "created_at": random_date(365).strftime("%Y-%m-%d %H:%M:%S"),
            })
            share_id += 1
    return shares

def generate_hashtags(posts):
    hashtag_rows = []
    hid = 1
    for post in posts:
        for tag in post["hashtags"].split(","):
            hashtag_rows.append({
                "id": hid,
                "post_id": post["id"],
                "tag": tag.strip(),
            })
            hid += 1
    return hashtag_rows

def generate_all():
    random.seed(42)
    users    = generate_users()
    posts    = generate_posts(users)
    likes    = generate_likes(posts, users)
    comments = generate_comments(posts, users)
    shares   = generate_shares(posts, users)
    hashtags = generate_hashtags(posts)
    return users, posts, likes, comments, shares, hashtags
