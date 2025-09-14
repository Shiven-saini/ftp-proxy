# FTP to HTTP Proxy - ARGO Data Browser

A web application that provides HTTP access to FTP servers, specifically designed for browsing the IFREMER ARGO oceanographic data repository.

## Features

- 🌐 **FTP to HTTP Bridge**: Access FTP servers through a modern web interface
- 📁 **Directory Browser**: Navigate through directory structures with an intuitive UI
- 📊 **File Information**: View file sizes, modification dates, and directory statistics
- ⬇️ **Direct Downloads**: Download files directly through the web interface
- 🎨 **Modern UI**: Responsive design with a clean, professional interface
- 🔒 **Anonymous Access**: Connects to FTP servers that support anonymous authentication

## Target FTP Server

This application is configured to browse the IFREMER ARGO data repository:
- **Server**: `ftp.ifremer.fr`
- **Path**: `/ifremer/argo`
- **Authentication**: Anonymous (no password required)

## Installation

### Prerequisites

- Python 3.7 or higher
- pip (Python package manager)

### Setup

1. **Clone or download the project files**

2. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

3. **Run the application**:
   ```bash
   python app.py
   ```

4. **Access the web interface**:
   Open your browser and navigate to: `http://localhost:5000`

## Usage

### Web Interface

1. **Browse Directories**: Click on folder icons or directory names to navigate
2. **View File Details**: File sizes and modification dates are displayed in the table
3. **Download Files**: Click the "Download" button next to any file
4. **Navigate**: Use the breadcrumb navigation at the top to move between directories
5. **Statistics**: View current directory statistics (files, directories, total size)

### API Endpoints

The application also provides REST API endpoints:

#### Browse Directory
```
GET /api/browse?path=/path/to/directory
```

Response:
```json
{
  "success": true,
  "path": "/path/to/directory",
  "parent_path": "/path/to",
  "items": [
    {
      "name": "filename.txt",
      "is_directory": false,
      "size": 1024,
      "modified": "2023-12-15T10:30:00",
      "permissions": "-rw-r--r--"
    }
  ]
}
```

#### Download File
```
GET /api/download?path=/path/to/file.txt
```

Returns the file as a binary download.

#### Get File Information
```
GET /api/file-info?path=/path/to/file.txt
```

Response:
```json
{
  "success": true,
  "path": "/path/to/file.txt",
  "size": 1024,
  "exists": true
}
```

## Configuration

You can modify the FTP server settings in `app.py`:

```python
# FTP server configuration
FTP_HOST = 'ftp.ifremer.fr'
FTP_BASE_PATH = '/ifremer/argo'
```

## File Structure

```
sih-2025/
├── app.py              # Main Flask application
├── ftp_client.py       # FTP client wrapper class
├── requirements.txt    # Python dependencies
├── templates/
│   └── index.html     # Web interface template
└── README.md          # This file
```

## Technical Details

### Backend (Python/Flask)

- **Flask**: Web framework for HTTP server and API endpoints
- **ftplib**: Python's built-in FTP client library
- **Threading**: Connection management and thread safety
- **Error Handling**: Comprehensive error handling for FTP operations

### Frontend (HTML/CSS/JavaScript)

- **Responsive Design**: Works on desktop and mobile devices
- **Modern CSS**: Gradient backgrounds, animations, and modern styling
- **JavaScript**: Dynamic content loading and user interaction
- **REST API Integration**: Communicates with backend via AJAX calls

### FTP Client Features

- **Connection Management**: Automatic connection retry and persistence
- **Directory Parsing**: Robust parsing of FTP LIST command output
- **File Operations**: Download, size checking, and existence verification
- **Error Handling**: Graceful handling of network and FTP errors

## Security Considerations

- The application only supports anonymous FTP access
- No authentication is implemented on the HTTP interface
- Files are streamed through the application server
- For production use, consider adding authentication and rate limiting

## Troubleshooting

### Common Issues

1. **Connection Refused**: Check if the FTP server is accessible from your network
2. **Permission Denied**: Ensure the FTP server allows anonymous access
3. **Slow Downloads**: Large files are streamed through the application server
4. **Port Issues**: The application runs on port 5000 by default

### Debug Mode

The application runs in debug mode by default. For production deployment:

```python
app.run(debug=False, host='0.0.0.0', port=5000)
```

## License

This project is open source and available under the MIT License.

## Contributing

Feel free to submit issues, feature requests, or pull requests to improve the application.

## About ARGO Data

The ARGO program is an international collaboration that collects information from inside the ocean using a fleet of robotic instruments that drift with the ocean currents and move up and down between the surface and a mid-water level. This application provides easy access to this valuable oceanographic data.
