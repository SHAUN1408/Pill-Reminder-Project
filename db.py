import psycopg2
import urllib.parse as urlparse
import os
import logging

# Configure logging
logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(levelname)s - %(message)s")
logger = logging.getLogger(__name__)

# Your connection string
DATABASE_URL = "postgresql://neondb_owner:npg_jNb2k9DuFEYC@ep-fancy-water-a1esg79w-pooler.ap-southeast-1.aws.neon.tech/neondb?sslmode=require"

def get_db_connection():
    try:
        # Parse the connection URL
        url = urlparse.urlparse(DATABASE_URL)
        
        # Extract database credentials
        dbname = url.path[1:]  # Remove leading '/'
        user = url.username
        password = url.password
        host = url.hostname
        port = url.port
        sslmode = urlparse.parse_qs(url.query).get("sslmode", ["prefer"])[0]

        # Connect to PostgreSQL
        conn = psycopg2.connect(
            dbname=dbname,
            user=user,
            password=password,
            host=host,
            port=port,
            sslmode=sslmode
        )
        logger.info("✅ Database connection successful")
        
        return conn
    except Exception as e:
        logger.error("❌ Database connection failed: %s", e)
        return None
