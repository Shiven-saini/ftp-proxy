import ftplib
import os
import stat
from datetime import datetime
from typing import List, Dict, Optional, Union
import threading
import time

class FTPProxyClient:
    """FTP client wrapper for the proxy service"""
    
    def __init__(self, host: str, user: str = 'anonymous', password: str = ''):
        self.host = host
        self.user = user
        self.password = password
        self.ftp = None
        self._lock = threading.Lock()
        self._last_activity = time.time()
        
    def connect(self):
        """Establish FTP connection"""
        try:
            if self.ftp:
                self.ftp.quit()
        except:
            pass
            
        self.ftp = ftplib.FTP()
        self.ftp.connect(self.host)
        self.ftp.login(self.user, self.password)
        self._last_activity = time.time()
        
    def ensure_connected(self):
        """Ensure FTP connection is active"""
        with self._lock:
            try:
                if not self.ftp:
                    self.connect()
                else:
                    # Test connection with NOOP
                    self.ftp.voidcmd("NOOP")
                    self._last_activity = time.time()
            except:
                self.connect()
    
    def list_directory(self, path: str = '/') -> List[Dict]:
        """List directory contents with file info"""
        self.ensure_connected()
        
        items = []
        
        try:
            # Store current directory to restore later
            current_dir = self.ftp.pwd()
            
            # Change to the target directory
            if path and path != '/':
                self.ftp.cwd(path)
            elif path == '/':
                # Go to root directory
                self.ftp.cwd('/')
            
            # Get detailed directory listing
            lines = []
            self.ftp.retrlines('LIST', lines.append)
            
            for line in lines:
                item_info = self._parse_list_line(line)
                if item_info:
                    items.append(item_info)
            
            # Restore original directory
            try:
                self.ftp.cwd(current_dir)
            except:
                pass
                    
        except ftplib.error_perm as e:
            if "550" in str(e):  # Directory not found
                return []
            raise
        except Exception as e:
            print(f"Error listing directory {path}: {e}")
            return []
        
        return items
    
    def _parse_list_line(self, line: str) -> Optional[Dict]:
        """Parse a line from FTP LIST command"""
        try:
            parts = line.split()
            if len(parts) < 9:
                return None
                
            permissions = parts[0]
            is_directory = permissions.startswith('d')
            
            # Size is usually at index 4 for files, but can vary
            size = 0
            if not is_directory:
                try:
                    size = int(parts[4])
                except (ValueError, IndexError):
                    size = 0
            
            # Date and time parts (can be month day year or month day time)
            date_parts = parts[5:8]
            
            # Filename is everything after the date/time
            filename = ' '.join(parts[8:])
            
            # Parse date
            try:
                date_str = ' '.join(date_parts)
                # Handle different date formats
                if ':' in date_parts[2]:  # Current year format: "Dec 15 14:30"
                    current_year = datetime.now().year
                    modified_time = datetime.strptime(f"{date_str} {current_year}", "%b %d %H:%M %Y")
                else:  # Full year format: "Dec 15 2023"
                    modified_time = datetime.strptime(date_str, "%b %d %Y")
            except:
                modified_time = datetime.now()
            
            return {
                'name': filename,
                'is_directory': is_directory,
                'size': size,
                'modified': modified_time.isoformat(),
                'permissions': permissions
            }
            
        except Exception as e:
            print(f"Error parsing list line '{line}': {e}")
            return None
    
    def get_file_size(self, path: str) -> int:
        """Get size of a specific file"""
        self.ensure_connected()
        
        try:
            return self.ftp.size(path)
        except:
            return 0
    
    def download_file(self, remote_path: str, local_file_obj):
        """Download file to a file-like object"""
        self.ensure_connected()
        
        try:
            self.ftp.retrbinary(f'RETR {remote_path}', local_file_obj.write)
        except Exception as e:
            print(f"Error downloading file {remote_path}: {e}")
            raise
    
    def file_exists(self, path: str) -> bool:
        """Check if file exists"""
        self.ensure_connected()
        
        try:
            self.ftp.size(path)
            return True
        except:
            return False
    
    def close(self):
        """Close FTP connection"""
        if self.ftp:
            try:
                self.ftp.quit()
            except:
                pass
            self.ftp = None
