# ---------------------------------------------------------------------
# Database File Storage (PostgreSQL only)
# ---------------------------------------------------------------------
# Copyright (C) 2007-2026 The NOC Project
# See LICENSE for details
# ---------------------------------------------------------------------

# Third-party modules
import psycopg
from django.core.files.base import ContentFile
from django.core.files.storage import Storage


class DatabaseStorage(Storage):
    """
    Database File Storage (PostgreSQL)
    Stores files in database table.
    Table must have at least following columns:
      File Name (Character Type) - contains full virtual path
      Binary Data (BYTEA) - File content
      Size (Integer Type) - File size (in octets)
      Modification Time (Timestamp) - Last modification time
    Table name and field names must be set up via
    "option" variable. "option" is a hash with following keys:
      db_table
      name_field
      data_field
      size field
      mtime_field
    """

    def __init__(self, option) -> None:
        self.db_table = option["db_table"]
        self.name_field = option["name_field"]
        self.data_field = option["data_field"]
        self.size_field = option["size_field"]
        self.mtime_field = option["mtime_field"]

    def get_cursor(self):
        # Third-party modules
        from django.db import connection

        return connection.cursor()

    def _open(self, name, mode: str = "rb"):
        """
        Internal implementation of the open()

        Args:
            name: Full path
            mode: File mode (ignored)
        Returns:
            File object or None
        """
        cursor = self.get_cursor()
        cursor.execute(
            f"SELECT {self.data_field} FROM {self.db_table} WHERE {self.name_field}=%s", [name]
        )
        row = cursor.fetchone()
        if row is None:
            return None
        return ContentFile(row[0])

    def _save(self, name, content):
        """
        Args:
            name: Full path
            content: File object
        Returns:
            File name
        """
        cursor = self.get_cursor()
        binary = content.read()
        size = len(binary)
        binary = psycopg.Binary(binary)
        if self.exists(name):
            cursor.execute(
                f"UPDATE {self.db_table} "
                f"SET {self.data_field}=%s, {self.mtime_field}='now', {self.size_field}=%s "
                f"WHERE {self.name_field}=%s",
                [binary, size, name],
            )
        else:
            cursor.execute(
                f"INSERT INTO {self.db_table} "
                f"({self.name_field}, {self.mtime_field}, {self.size_field}, {self.data_field}) "
                f"VALUES (%s, 'now', %s, %s)",
                [name, size, binary],
            )
        return name

    def exists(self, name):
        """
        Check file exists
        Args:
            name: Full path
        Returns:
            True if file exists
        """
        cursor = self.get_cursor()
        cursor.execute(f"SELECT COUNT(*) FROM {self.db_table} WHERE {self.name_field}=%s", [name])
        return cursor.fetchone()[0] > 0

    # ty: ignore[incompatible-method-override]  # DB storage is not a filesystem
    def path(self, name) -> None:
        """
        Returns full filesystem path as specified in Storage API.
        Raises NotImplementedError because Storage is not related to filesystem

        Returns:
            Result of returns full filesystem path as specified in storage api.
        """
        raise NotImplementedError

    def size(self, name):
        """
        Get file size
        Args:
            name: Full name
        Returns:
            File size
        """
        cursor = self.get_cursor()
        cursor.execute(
            f"SELECT {self.size_field} FROM {self.db_table} WHERE {self.name_field}=%s", [name]
        )
        row = cursor.fetchone()
        if row:
            return row[0]
        return 0

    # ty: ignore[incompatible-method-override]  # DB storage is not a filesystem
    def url(self, name) -> None:
        pass

    def delete(self, name) -> None:
        """
        Deletes file
        Args:
            name: Full path
        Returns:
            Result of deletes file.
        """
        cursor = self.get_cursor()
        cursor.execute(f"DELETE FROM {self.db_table} WHERE {self.name_field}=%s", [name])

    def get_available_name(self, name, max_length=None):
        """
        Returns converted file name (Required by Storage API)
        Returns:
            Result of returns converted file name (required by storage api).
        """
        return name

    def listdir(self, name):
        """
        Returns a directory listing

        Args:
            name: Full path of directory
        Returns:
            List of file names
        """
        cursor = self.get_cursor()
        if not name.endswith("/"):
            name += "/"
        ln = len(name)
        name = name.replace("'", "\\'")
        regexp = f"^{name}[^/]+/?$"
        cursor.execute(
            f"SELECT {self.name_field} FROM {self.db_table} WHERE {self.name_field} ~ %s",
            [regexp],
        )
        return [x[0][ln:] for x in cursor.fetchall()]

    def stat(self, name):
        """
        Get file stats. Stats is a hash of:
        * name - full path
        * size - file size
        * mtime - last modification time
        Returns:
            Result of get file stats. stats is a hash of:.
        """
        cursor = self.get_cursor()
        cursor.execute(
            f"SELECT {self.size_field}, {self.mtime_field} FROM {self.db_table} "
            f"WHERE {self.name_field}=%s",
            [name],
        )
        row = cursor.fetchone()
        if row:
            return {"name": "name", "size": row[0], "mtime": row[1]}
        return None

    def set_mtime(self, name, mtime) -> None:
        """
        Set file's mtime
        Returns:
            Result of set file's mtime.
        """
        cursor = self.get_cursor()
        cursor.execute(
            f"UPDATE {self.db_table} SET {self.mtime_field}=%s WHERE {self.name_field}=%s",
            [mtime, name],
        )
