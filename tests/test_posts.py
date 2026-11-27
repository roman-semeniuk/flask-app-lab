import unittest
from datetime import datetime, timedelta
from app import create_app, db
from app.posts.models import Post


class PostTestCase(unittest.TestCase):
    def setUp(self):
        self.app = create_app("testing")
        self.client = self.app.test_client()
        with self.app.app_context():
            db.create_all()

    def tearDown(self):
        with self.app.app_context():
            db.session.remove()
            db.drop_all()

    def test_create_post(self):
        with self.app.app_context():
            response = self.client.post(
                "/post/create",
                data={
                    "title": "My first post",
                    "content": "This is TDD!",
                    "category": "tech",
                    "is_active": "y",
                },
                follow_redirects=True,
            )

            self.assertEqual(response.status_code, 200)
            self.assertIn("Пост успішно додано!".encode("utf-8"), response.data)

            post = db.session.scalar(db.select(Post).where(Post.title == "My first post"))
            self.assertIsNotNone(post)
            self.assertEqual(post.content, "This is TDD!")
            self.assertEqual(post.category, "tech")
            self.assertTrue(post.is_active)
            self.assertEqual(post.author, "Anonymous")

    def test_create_post_with_session_author(self):
        with self.client.session_transaction() as sess:
            sess["username"] = "user1"

        with self.app.app_context():
            response = self.client.post(
                "/post/create",
                data={
                    "title": "Session post",
                    "content": "Post created by logged in user",
                    "category": "news",
                    "is_active": "y",
                },
                follow_redirects=True,
            )
            self.assertEqual(response.status_code, 200)
            post = db.session.scalar(db.select(Post).where(Post.title == "Session post"))
            self.assertIsNotNone(post)
            self.assertEqual(post.author, "user1")

    def test_create_post_invalid(self):
        with self.app.app_context():
            response = self.client.post(
                "/post/create",
                data={
                    "title": "A",
                    "content": "",
                    "category": "tech",
                },
            )
            self.assertEqual(response.status_code, 200)
            post = db.session.scalar(db.select(Post))
            self.assertIsNone(post)

    def test_list_posts(self):
        with self.app.app_context():
            now = datetime.now()
            old_post = Post(
                title="Older Post",
                content="Old content",
                category="news",
                is_active=True,
                posted=now - timedelta(hours=2),
            )
            new_post = Post(
                title="Newer Post",
                content="New content",
                category="tech",
                is_active=True,
                posted=now,
            )
            hidden_post = Post(
                title="Hidden Post",
                content="Inactive content",
                category="other",
                is_active=False,
                posted=now + timedelta(hours=1),
            )
            db.session.add_all([old_post, new_post, hidden_post])
            db.session.commit()

        response = self.client.get("/post")
        self.assertEqual(response.status_code, 200)
        html = response.data.decode("utf-8")
        self.assertIn("Newer Post", html)
        self.assertIn("Older Post", html)
        self.assertNotIn("Hidden Post", html)
        self.assertLess(html.index("Newer Post"), html.index("Older Post"))

    def test_view_post_detail(self):
        with self.app.app_context():
            post = Post(
                title="Detail Post",
                content="Detailed content text",
                category="publication",
                author="admin",
                is_active=True,
            )
            db.session.add(post)
            db.session.commit()
            post_id = post.id

        response = self.client.get(f"/post/{post_id}")
        self.assertEqual(response.status_code, 200)
        html = response.data.decode("utf-8")
        self.assertIn("Detail Post", html)
        self.assertIn("Detailed content text", html)
        self.assertIn("admin", html)

    def test_update_post(self):
        with self.app.app_context():
            post = Post(
                title="Original Title",
                content="Original Content",
                category="news",
                is_active=True,
            )
            db.session.add(post)
            db.session.commit()
            post_id = post.id

        response = self.client.post(
            f"/post/{post_id}/update",
            data={
                "title": "Updated Title",
                "content": "Updated Content",
                "category": "tech",
                "publish_date": "2026-11-27T12:00",
                "is_active": "y",
            },
            follow_redirects=True,
        )
        self.assertEqual(response.status_code, 200)
        self.assertIn("Пост успішно оновлено!".encode("utf-8"), response.data)

        with self.app.app_context():
            updated = db.session.get(Post, post_id)
            self.assertEqual(updated.title, "Updated Title")
            self.assertEqual(updated.content, "Updated Content")
            self.assertEqual(updated.category, "tech")
            self.assertEqual(updated.posted, datetime(2026, 11, 27, 12, 0))

    def test_delete_post(self):
        with self.app.app_context():
            post = Post(
                title="Post To Delete",
                content="Will be removed",
                category="other",
                is_active=True,
            )
            db.session.add(post)
            db.session.commit()
            post_id = post.id

        confirm_response = self.client.get(f"/post/{post_id}/delete")
        self.assertEqual(confirm_response.status_code, 200)
        self.assertIn("Post To Delete".encode("utf-8"), confirm_response.data)

        delete_response = self.client.post(f"/post/{post_id}/delete", follow_redirects=True)
        self.assertEqual(delete_response.status_code, 200)
        self.assertIn("Пост успішно видалено!".encode("utf-8"), delete_response.data)

        with self.app.app_context():
            deleted = db.session.get(Post, post_id)
            self.assertIsNone(deleted)

    def test_404_not_found(self):
        response = self.client.get("/post/999")
        self.assertEqual(response.status_code, 404)
        self.assertIn(b"404", response.data)


if __name__ == "__main__":
    unittest.main()
