# Goscraper Windows Installation Guide

## 🚀 Quick Start for Windows Users

This folder contains the **Windows-optimized version** of Goscraper by Moshi Moshi, designed specifically for Windows 10/11 users.

## 📋 Prerequisites

### Required Software
1. **Python 3.8 or higher**
   - Download from: https://www.python.org/downloads/
   - ⚠️ **IMPORTANT**: Check "Add Python to PATH" during installation

2. **Google Chrome Browser**
   - Download from: https://www.google.com/chrome/
   - Required for Selenium web scraping

### Required API Keys
1. **Groq API Key** (for AI content generation)
   - Sign up at: https://console.groq.com/
   - Free tier available

2. **SerpAPI Key** (for business search)
   - Sign up at: https://serpapi.com/
   - Free tier: 100 searches/month

## 🛠️ Installation Steps

### Step 1: Automated Setup
1. **Right-click** on `setup.bat`
2. Select **"Run as administrator"**
3. Follow the on-screen instructions
4. Wait for all packages to install

### Step 2: Configure API Keys
1. Open the `.env` file (created during setup)
2. Replace the placeholder values with your actual API keys:
   ```
   GROQ_API_KEY=your_actual_groq_key_here
   SERPAPI_KEY=your_actual_serpapi_key_here
   ```

### Step 3: Launch the Application
1. **Double-click** `launch.bat`
2. Wait for the application to start
3. Your browser will automatically open to the Goscraper interface

## 📁 File Structure
```
Windows scraper/
├── google.py              # Main application file
├── requirements.txt       # Python dependencies
├── setup.bat             # Windows setup script
├── launch.bat            # Windows launcher script
├── .env.template         # Environment variables template
├── README_WINDOWS.md     # This file
└── logo2.png            # Application logo (if available)
```

## 🔧 Troubleshooting

### Common Issues and Solutions

#### Python Not Found
```
[ERROR] Python is not installed or not in PATH!
```
**Solution**: 
- Reinstall Python from python.org
- Make sure to check "Add Python to PATH"
- Restart your computer after installation

#### Package Installation Fails
```
[ERROR] Failed to install some packages!
```
**Solutions**:
1. Run Command Prompt as Administrator
2. Update pip: `python -m pip install --upgrade pip`
3. Try manual installation: `pip install streamlit`

#### Chrome/ChromeDriver Issues
```
ChromeDriver not found or incompatible
```
**Solutions**:
1. Update Google Chrome to latest version
2. Clear browser cache
3. Restart the application

#### Firewall/Antivirus Blocking
**Symptoms**: Application won't start or network errors
**Solutions**:
1. Add Python to Windows Firewall exceptions
2. Temporarily disable antivirus during setup
3. Add the scraper folder to antivirus exclusions

### Port Already in Use
```
Port 8501 is already in use
```
**Solution**: Close any other Streamlit applications or restart your computer

## 🎯 Windows-Specific Features

### Enhanced Error Handling
- Colored console output for better readability
- Windows-specific error messages
- Automatic dependency checking

### Performance Optimizations
- Windows-optimized ChromeDriver management
- Improved memory handling for large datasets
- Better file path handling for Windows

### Additional Dependencies
- `pywin32`: Windows-specific Python extensions
- `wmi`: Windows Management Instrumentation
- `colorama`: Colored terminal output
- `psutil`: System and process utilities

## 🚀 Usage Guide

### Method 1: Business Search
1. Open the application using `launch.bat`
2. Enter your API keys in the sidebar
3. Go to "Business Scraping" tab
4. Enter search criteria (e.g., "restaurants in New York")
5. Click "Search Businesses"
6. Download the results

### Method 2: CSV Processing
1. Prepare a CSV with company names and websites
2. Go to "Email Scraper using Websites" tab
3. Upload your CSV file
4. Click "Complete Processing"
5. Download email-ready results

## 📊 Performance Tips for Windows

### Optimize Performance
1. **Close unnecessary applications** during large scraping sessions
2. **Use SSD storage** for better file I/O performance
3. **Ensure stable internet** for reliable API calls
4. **Run as Administrator** for better system access

### Batch Processing
- Process 20-50 businesses at a time for optimal performance
- Use the built-in progress tracking
- Allow 2-3 seconds delay between requests

## 🔒 Security Considerations

### API Key Security
- Never share your `.env` file
- Use environment variables for production
- Rotate API keys regularly

### Firewall Configuration
- Allow Python through Windows Firewall
- Open port 8501 for Streamlit (local only)
- Use VPN if scraping from corporate networks

## 📞 Windows Support

### System Requirements
- **OS**: Windows 10/11 (64-bit recommended)
- **RAM**: Minimum 4GB (8GB recommended)
- **Storage**: 2GB free space
- **Network**: Stable internet connection

### Compatibility
- ✅ Windows 10 (version 1909 or later)
- ✅ Windows 11 (all versions)
- ✅ Windows Server 2019/2022
- ❌ Windows 7/8 (not supported)

## 🔄 Updates and Maintenance

### Updating the Application
1. Download the latest version
2. Replace the old files (keep your `.env` file)
3. Run `setup.bat` again if new dependencies are added

### Regular Maintenance
- Update Chrome browser monthly
- Check for Python updates quarterly
- Monitor API usage and quotas

## 📈 Advanced Configuration

### Custom ChromeDriver Path
If you need to use a specific ChromeDriver version:
```
# Add to .env file
CHROMEDRIVER_PATH=C:\path\to\chromedriver.exe
```

### Proxy Configuration
For corporate networks:
```python
# Add to google.py if needed
proxies = {
    'http': 'http://proxy.company.com:8080',
    'https': 'https://proxy.company.com:8080'
}
```

---

## 🎉 Ready to Generate Leads!

Once setup is complete, you'll have a powerful lead generation tool that can:
- 🔍 Find businesses automatically
- 📧 Extract email addresses
- 🧠 Analyze website content
- ✍️ Generate personalized emails
- 📊 Export ready-to-use data

**Happy scraping! 🚀**

---
*Powered by Moshi Moshi | Windows Optimized | © 2025*
