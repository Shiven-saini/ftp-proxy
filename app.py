from flask import Flask, request, jsonify, send_file, render_template, Response
import io
import os
import urllib.parse
from ftp_client import FTPProxyClient

app = Flask(__name__)

# FTP server configuration
FTP_HOST = 'ftp.ifremer.fr'
FTP_BASE_PATH = '/ifremer/argo'
FTP_ROOT_PATH = '/'

# Global FTP client instance
ftp_client = FTPProxyClient(FTP_HOST)

@app.route('/')
def index():
    """Serve the main frontend page"""
    return render_template('index.html')

@app.route('/api/browse')
def browse_directory():
    """Browse FTP directory structure"""
    path = request.args.get('path', '')
    use_root = request.args.get('root', 'false').lower() == 'true'
    
    # Construct full FTP path
    if use_root:
        # Use absolute root path
        if path == '' or path == '/':
            full_path = '/'
        elif path.startswith('/'):
            full_path = path
        else:
            full_path = '/' + path
    else:
        # Use ARGO base path (default behavior)
        if path == '' or path == '/':
            full_path = FTP_BASE_PATH
        elif path.startswith('/'):
            full_path = FTP_BASE_PATH + path
        else:
            full_path = FTP_BASE_PATH + '/' + path
    
    print(f"Browsing: path='{path}', use_root={use_root}, full_path='{full_path}'")
    
    try:
        items = ftp_client.list_directory(full_path)
        
        # Add navigation info
        parent_path = ''
        if path and path != '/':
            path_parts = path.strip('/').split('/')
            if len(path_parts) > 1:
                parent_path = '/' + '/'.join(path_parts[:-1])
            elif len(path_parts) == 1 and use_root:
                parent_path = '/'
        
        return jsonify({
            'success': True,
            'path': path,
            'parent_path': parent_path,
            'use_root': use_root,
            'full_path': full_path,
            'items': items
        })
        
    except Exception as e:
        print(f"Error browsing directory: {e}")
        return jsonify({
            'success': False,
            'error': str(e),
            'path': path,
            'use_root': use_root
        }), 500

@app.route('/api/download')
def download_file():
    """Download file from FTP server via HTTP"""
    path = request.args.get('path', '')
    use_root = request.args.get('root', 'false').lower() == 'true'
    
    if not path:
        return jsonify({'error': 'No file path specified'}), 400
    
    # Construct full FTP path
    if use_root:
        if path.startswith('/'):
            full_path = path
        else:
            full_path = '/' + path
    else:
        if path.startswith('/'):
            full_path = FTP_BASE_PATH + path
        else:
            full_path = FTP_BASE_PATH + '/' + path
    
    try:
        # Check if file exists
        if not ftp_client.file_exists(full_path):
            return jsonify({'error': 'File not found'}), 404
        
        # Get file size for Content-Length header
        file_size = ftp_client.get_file_size(full_path)
        
        # Create a file-like object to store the downloaded data
        file_data = io.BytesIO()
        
        # Download the file
        ftp_client.download_file(full_path, file_data)
        file_data.seek(0)
        
        # Get filename from path
        filename = os.path.basename(path)
        
        # Return file as download
        return send_file(
            file_data,
            as_attachment=True,
            download_name=filename,
            mimetype='application/octet-stream'
        )
        
    except Exception as e:
        return jsonify({'error': f'Download failed: {str(e)}'}), 500

@app.route('/api/file-info')
def get_file_info():
    """Get detailed information about a file"""
    path = request.args.get('path', '')
    
    if not path:
        return jsonify({'error': 'No file path specified'}), 400
    
    # Construct full FTP path
    if path.startswith('/'):
        full_path = FTP_BASE_PATH + path
    else:
        full_path = FTP_BASE_PATH + '/' + path
    
    try:
        # Get file size
        file_size = ftp_client.get_file_size(full_path)
        
        return jsonify({
            'success': True,
            'path': path,
            'size': file_size,
            'exists': file_size > 0 or ftp_client.file_exists(full_path)
        })
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@app.route('/api/stream')
def stream_file():
    """Stream file content for preview"""
    path = request.args.get('path', '')
    start_byte = int(request.args.get('start', 0))
    end_byte = int(request.args.get('end', 1024))  # Default to first 1KB
    
    if not path:
        return jsonify({'error': 'No file path specified'}), 400
    
    # Construct full FTP path
    if path.startswith('/'):
        full_path = FTP_BASE_PATH + path
    else:
        full_path = FTP_BASE_PATH + '/' + path
    
    try:
        # Download the file portion
        file_data = io.BytesIO()
        ftp_client.download_file(full_path, file_data)
        
        # Seek to start position and read the requested portion
        file_data.seek(start_byte)
        content = file_data.read(end_byte - start_byte)
        
        return Response(content, mimetype='application/octet-stream')
        
    except Exception as e:
        return jsonify({'error': f'Stream failed: {str(e)}'}), 500

@app.errorhandler(404)
def not_found(error):
    return jsonify({'error': 'Endpoint not found'}), 404

@app.errorhandler(500)
def internal_error(error):
    return jsonify({'error': 'Internal server error'}), 500

if __name__ == '__main__':
    # Test FTP connection on startup
    try:
        ftp_client.connect()
        print(f"Successfully connected to {FTP_HOST}")
        print(f"Base path: {FTP_BASE_PATH}")
    except Exception as e:
        print(f"Warning: Could not connect to FTP server on startup: {e}")
    
    app.run(debug=True, host='0.0.0.0', port=5000)
