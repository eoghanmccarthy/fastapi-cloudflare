from fastapi import FastAPI, HTTPException, Depends, File, UploadFile, Form
from fastapi.middleware.cors import CORSMiddleware
from dotenv import load_dotenv
from .utils import serialize_list, deserialize_list
from .schema import PostCreate, PostUpdate, PostResponse
from .clients.d1_client import SimpleD1Client
from .clients.r2_client import SimpleR2Client

# Load environment variables
load_dotenv()

app = FastAPI(title="FastAPI Cloudflare", version="1.0.0")


# Dependency injection
def get_d1_client():
    return SimpleD1Client()

def get_r2_client():
    return SimpleR2Client()


@app.get("/")
def read_root():
    return {
        "message": "FastAPI Cloudflare Backend is running!",
        "status": "running",
    }


# Usage in your health check:
@app.get("/health")
async def health_check(
        d1: SimpleD1Client = Depends(get_d1_client),
        r2: SimpleR2Client = Depends(get_r2_client)
):
    try:
        # Test D1 connection
        await d1.test_connection()

        # Test R2 connection
        await r2.test_connection()

        return {
            "status": "healthy",
            "database": "connected",
            "storage": "connected"
        }
    except Exception as e:
        raise HTTPException(status_code=503, detail=f"Health check failed: {str(e)}")


@app.post("/init-db")
async def initialize_database(d1: SimpleD1Client = Depends(get_d1_client)):
    """Initialize database tables - run this once after deployment"""
    try:
        # Create posts table with media support
        await d1.execute_query("""
                               CREATE TABLE IF NOT EXISTS posts
                               (
                                   id          INTEGER PRIMARY KEY AUTOINCREMENT,
                                   content     TEXT NOT NULL,
                                   category    TEXT,
                                   tags        TEXT,
                                   has_media   BOOLEAN DEFAULT FALSE,
                                   media_urls  TEXT,
                                   media_types TEXT,
                                   published   BOOLEAN DEFAULT FALSE,
                                   created_at  DATETIME DEFAULT CURRENT_TIMESTAMP,
                                   updated_at  DATETIME DEFAULT CURRENT_TIMESTAMP
                               )
                               """)

        return {"message": "Posts table initialized successfully"}
    except Exception as e:
        print(f"Database initialization failed: {e}")
        raise HTTPException(status_code=500, detail="Failed to initialize database")


@app.post("/upload")
async def upload_media(
        file: UploadFile = File(...),
        r2: SimpleR2Client = Depends(get_r2_client)
):
    """Upload a media file to R2 storage and return the URL"""
    try:
        # Validate file type
        allowed_types = ["image/jpeg", "image/jpg", "image/png", "image/gif", "image/webp"]
        if file.content_type not in allowed_types:
            raise HTTPException(
                status_code=400,
                detail=f"File type {file.content_type} not allowed. Use: {', '.join(allowed_types)}"
            )

        # Validate file size (optional - e.g., max 10MB)
        max_size = 10 * 1024 * 1024  # 10MB in bytes
        file.file.seek(0, 2)  # Seek to end
        file_size = file.file.tell()
        file.file.seek(0)  # Reset to beginning

        if file_size > max_size:
            raise HTTPException(
                status_code=400,
                detail=f"File too large. Maximum size is {max_size // (1024 * 1024)}MB"
            )

        # Upload to R2
        file_url = await r2.upload_file(file)

        return {
            "url": file_url,
            "type": "image",
            "filename": file.filename,
            "size": file_size,
            "content_type": file.content_type
        }

    except HTTPException:
        raise
    except Exception as e:
        print(f"Error uploading file: {e}")
        raise HTTPException(status_code=500, detail="Failed to upload file")


@app.post("/posts", response_model=PostResponse, status_code=201)
async def create_post(post: PostCreate, d1: SimpleD1Client = Depends(get_d1_client)):
    """Create a new post"""
    try:
        # Convert lists to JSON strings for database storage
        tags_json = serialize_list(post.tags)
        media_urls_json = serialize_list(post.media_urls)
        media_types_json = serialize_list(post.media_types)

        result = await d1.execute_query("""
                                        INSERT INTO posts 
                                        (
                                            content,
                                            category,
                                            tags,
                                            has_media,
                                            media_urls,
                                            media_types
                                        )
                                        VALUES (?, ?, ?, ?, ?, ?)
                                        RETURNING *""",
                                        [
                                            post.content,
                                            post.category,
                                            tags_json,
                                            post.has_media,
                                            media_urls_json,
                                            media_types_json
                                        ]
                                        )

        if result and result[0]["results"]:
            created_post = result[0]["results"][0]

            # Convert JSON strings back to lists for response
            created_post["tags"] = deserialize_list(created_post.get("tags"))
            created_post["media_urls"] = deserialize_list(created_post.get("media_urls"))
            created_post["media_types"] = deserialize_list(created_post.get("media_types"))

            return created_post
        else:
            raise HTTPException(status_code=500, detail="Failed to create post")

    except Exception as e:
        print(f"Error creating post: {e}")
        raise HTTPException(status_code=500, detail="Failed to create post")


@app.delete("/posts/{post_id}")
async def delete_post(post_id: int, d1: SimpleD1Client = Depends(get_d1_client)):
    """Delete a post by ID"""
    try:
        result = await d1.execute_query(
            "DELETE FROM posts WHERE id = ? RETURNING id",
            [post_id]
        )

        if result and result[0]["results"]:
            return {"message": f"Post {post_id} deleted successfully"}
        else:
            raise HTTPException(status_code=404, detail="Post not found")

    except HTTPException:
        raise
    except Exception as e:
        print(f"Error deleting post {post_id}: {e}")
        raise HTTPException(status_code=500, detail="Failed to delete post")