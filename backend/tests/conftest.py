import os,tempfile
# Keep tests isolated from any developer's local database.
_path=tempfile.mktemp(suffix=".db")
os.environ["DATABASE_URL"]="sqlite:///"+_path
