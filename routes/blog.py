"""
Blog routes — file-based storage, no database.

Posts are read and written to  backend/data/blog.json.
Admin key is set via BLOG_ADMIN_KEY environment variable.

GET    /api/blog              — list all posts (public)
GET    /api/blog/admin-ping   — verify admin key
GET    /api/blog/<slug>       — single post (public)
POST   /api/blog              — create post  (admin)
PUT    /api/blog/<slug>       — update post  (admin)
DELETE /api/blog/<slug>       — delete post  (admin)
"""

import os
import re
import json
import datetime
from pathlib import Path
from flask import Blueprint, request, jsonify

blog_bp = Blueprint('blog', __name__)

ADMIN_KEY = os.getenv('BLOG_ADMIN_KEY', 'sunarch-blog')

# On Vercel the deployed filesystem is read-only; use /tmp for writes.
# On Render and local dev the project path is writable directly.
_SEED_FILE     = Path(__file__).parent.parent / 'data' / 'blog.json'
_READONLY_FS   = bool(os.getenv('VERCEL'))
DATA_FILE      = Path('/tmp/blog.json') if _READONLY_FS else _SEED_FILE


# ─── File helpers ─────────────────────────────────────────────────────────────

def _load():
    if _READONLY_FS:
        if DATA_FILE.exists():
            return json.loads(DATA_FILE.read_text(encoding='utf-8'))
        # First request: seed /tmp from the deployed file so writes work
        if _SEED_FILE.exists():
            data = json.loads(_SEED_FILE.read_text(encoding='utf-8'))
            DATA_FILE.write_text(json.dumps(data, indent=2, ensure_ascii=False), encoding='utf-8')
            return data
        return []
    if DATA_FILE.exists():
        return json.loads(DATA_FILE.read_text(encoding='utf-8'))
    return []

def _save(posts):
    DATA_FILE.parent.mkdir(parents=True, exist_ok=True)
    DATA_FILE.write_text(
        json.dumps(posts, indent=2, ensure_ascii=False),
        encoding='utf-8'
    )

def _is_admin(req):
    return req.headers.get('X-Admin-Key') == ADMIN_KEY

def _slugify(title):
    slug = title.lower()
    slug = re.sub(r'[^a-z0-9\s-]', '', slug)
    slug = re.sub(r'\s+', '-', slug.strip())
    return slug[:80]


# ─── Routes ───────────────────────────────────────────────────────────────────

@blog_bp.route('/blog/admin-ping', methods=['GET'])
def admin_ping():
    if not _is_admin(request):
        return jsonify({'error': 'Unauthorized'}), 401
    return jsonify({'ok': True})


@blog_bp.route('/blog', methods=['GET'])
def list_posts():
    posts = _load()
    posts_sorted = sorted(posts, key=lambda p: p.get('date', ''), reverse=True)
    slim = [{k: v for k, v in p.items() if k != 'content'} for p in posts_sorted]
    return jsonify({'posts': slim, 'total': len(slim)})


@blog_bp.route('/blog/<slug>', methods=['GET'])
def get_post(slug):
    posts = _load()
    post = next((p for p in posts if p['slug'] == slug), None)
    if not post:
        return jsonify({'error': 'Post not found'}), 404
    return jsonify(post)


@blog_bp.route('/blog', methods=['POST'])
def create_post():
    if not _is_admin(request):
        return jsonify({'error': 'Unauthorized'}), 401

    data = request.get_json(silent=True)
    if not data or not data.get('title') or not data.get('content'):
        return jsonify({'error': 'title and content are required'}), 400

    posts = _load()
    slug = data.get('slug') or _slugify(data['title'])
    if any(p['slug'] == slug for p in posts):
        slug = f"{slug}-{datetime.date.today().strftime('%Y%m%d')}"

    post = {
        'slug': slug,
        'title': str(data['title'])[:200],
        'category': str(data.get('category', 'Architecture'))[:60],
        'categorySlug': str(data.get('categorySlug', 'architecture'))[:60],
        'excerpt': str(data.get('excerpt', ''))[:500],
        'content': str(data['content']),
        'author': str(data.get('author', 'SunArch Group'))[:100],
        'date': str(data.get('date', datetime.date.today().isoformat())),
        'readTime': str(data.get('readTime', '5 min read'))[:30],
        'tags': [str(t)[:50] for t in data.get('tags', [])][:10],
        'featured': bool(data.get('featured', False)),
    }
    posts.append(post)
    _save(posts)

    return jsonify({'success': True, 'slug': slug}), 201


@blog_bp.route('/blog/<slug>', methods=['PUT'])
def update_post(slug):
    if not _is_admin(request):
        return jsonify({'error': 'Unauthorized'}), 401

    posts = _load()
    post = next((p for p in posts if p['slug'] == slug), None)
    if not post:
        return jsonify({'error': 'Post not found'}), 404

    data = request.get_json(silent=True) or {}
    for field in ['title', 'category', 'categorySlug', 'excerpt', 'content',
                  'author', 'date', 'readTime', 'tags', 'featured']:
        if field in data:
            post[field] = data[field]

    _save(posts)
    return jsonify({'success': True})


@blog_bp.route('/blog/<slug>', methods=['DELETE'])
def delete_post(slug):
    if not _is_admin(request):
        return jsonify({'error': 'Unauthorized'}), 401

    posts = _load()
    before = len(posts)
    posts = [p for p in posts if p['slug'] != slug]
    if len(posts) == before:
        return jsonify({'error': 'Post not found'}), 404

    _save(posts)
    return jsonify({'success': True})
