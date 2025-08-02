# 🚀 Goscraper Windows Installation Guide

## 📋 Quick Installation (Recommended)

### For Most Users (Batch Files)
1. **Download** this "Windows scraper" folder
2. **Right-click** on `setup.bat` → **"Run as administrator"**
3. Wait for installation to complete
4. **Edit** the `.env` file with your API keys
5. **Double-click** `launch.bat` to start

### For PowerShell Users
1. **Right-click** on `setup.ps1` → **"Run with PowerShell"**
2. If prompted about execution policy, type `Y` and press Enter
3. Follow the same steps as above

---

## 🔧 Detailed Installation Steps

### Step 1: System Requirements Check

**Minimum Requirements:**
- Windows 10 (version 1909+) or Windows 11
- 4GB RAM (8GB recommended)
- 2GB free disk space
- Stable internet connection

**Required Software:**
- Python 3.8+ with pip
- Google Chrome browser
- Text editor (Notepad++ recommended)

### Step 2: Install Python

1. **Download Python:**
   - Go to https://www.python.org/downloads/
   - Download the latest Python 3.x version

2. **Install Python:**
   - Run the installer
   - ✅ **IMPORTANT**: Check "Add Python to PATH"
   - ✅ Check "Install pip"
   - Click "Install Now"

3. **Verify Installation:**
   - Open Command Prompt (Win+R, type `cmd`)
   - Type: `python --version`
   - Type: `pip --version`
   - Both should show version numbers

### Step 3: Install Google Chrome

1. Download from: https://www.google.com/chrome/
2. Install with default settings
3. Launch Chrome once to complete setup

### Step 4: Run Setup Script

1. **Extract** the Windows scraper folder to your desired location
2. **Right-click** on `setup.bat`
3. Select **"Run as administrator"**
4. Wait for all packages to install (this may take 5-10 minutes)

### Step 5: Configure API Keys

1. **Open** the `.env` file in a text editor
2. **Replace** the placeholder values:
   ```
   GROQ_API_KEY=your_actual_groq_key_here
   SERPAPI_KEY=your_actual_serpapi_key_here
   ```

**Getting API Keys:**

**Groq API Key (Free):**
1. Go to https://console.groq.com/
2. Sign up for a free account
3. Go to "API Keys" section
4. Create a new API key
5. Copy the key to your `.env` file

**SerpAPI Key (Free Tier):**
1. Go to https://serpapi.com/
2. Sign up for a free account
3. Go to "Dashboard" → "API Key"
4. Copy the key to your `.env` file

### Step 6: Launch the Application

1. **Double-click** `launch.bat`
2. Wait for "External URL" to appear in the console
3. Your browser will automatically open the application

---

## 🛠️ Manual Installation (Advanced Users)

If the automated setup doesn't work, try manual installation:

### Manual Python Package Installation
```cmd
pip install --upgrade pip
pip install streamlit>=1.28.0
pip install requests>=2.31.0
pip install pandas>=2.0.0
pip install beautifulsoup4>=4.12.0
pip install groq>=0.30.0
pip install python-dotenv>=1.0.0
pip install selenium>=4.15.0
pip install webdriver-manager>=4.0.0
pip install geopy>=2.4.0
pip install lxml>=4.9.0
pip install email-validator>=2.0.0
```

### Manual ChromeDriver Setup (if needed)
1. Check your Chrome version: Chrome menu → Help → About Google Chrome
2. Download matching ChromeDriver from: https://chromedriver.chromium.org/
3. Extract to a folder (e.g., `C:\chromedriver\`)
4. Add the path to your `.env` file:
   ```
   CHROMEDRIVER_PATH=C:\chromedriver\chromedriver.exe
   ```

---

## 🚨 Troubleshooting

### Run Diagnostic Tool
If you encounter issues, run the troubleshooting tool:
- **Double-click** `troubleshoot.bat`
- Follow the recommendations provided

### Common Issues and Solutions

#### 1. "Python is not recognized"
**Problem**: Python not in system PATH
**Solutions**:
- Reinstall Python and check "Add Python to PATH"
- Manually add Python to PATH:
  1. Search "Environment Variables" in Windows
  2. Edit System Environment Variables
  3. Add Python installation folder to PATH

#### 2. "Access Denied" or Permission Errors
**Problem**: Insufficient privileges
**Solutions**:
- Run Command Prompt as administrator
- Right-click scripts and "Run as administrator"
- Check antivirus isn't blocking installation

#### 3. Package Installation Fails
**Problem**: Network or proxy issues
**Solutions**:
```cmd
# Try with trusted hosts
pip install --trusted-host pypi.org --trusted-host pypi.python.org --trusted-host files.pythonhosted.org streamlit

# If behind corporate firewall
pip install --proxy http://proxy.company.com:8080 streamlit
```

#### 4. ChromeDriver Issues
**Problem**: Chrome version mismatch
**Solutions**:
- Update Chrome to latest version
- Clear Chrome cache: Settings → Privacy → Clear browsing data
- Use automatic ChromeDriver management (default behavior)

#### 5. Port 8501 Already in Use
**Problem**: Another Streamlit app running
**Solutions**:
- Close other terminal windows
- Restart computer
- Use different port: `streamlit run google.py --server.port 8502`

#### 6. Firewall Blocking
**Problem**: Windows Firewall blocking connections
**Solutions**:
1. Windows Security → Firewall & network protection
2. Allow an app through firewall
3. Add Python and Chrome to exceptions

#### 7. Antivirus False Positives
**Problem**: Antivirus blocking script execution
**Solutions**:
- Add scraper folder to antivirus exclusions
- Temporarily disable real-time protection during setup
- Use Windows Defender instead of third-party antivirus

---

## ⚡ Performance Optimization

### For Better Performance:
1. **Close unnecessary applications** during scraping
2. **Use SSD storage** for faster file operations
3. **Ensure stable internet** connection
4. **Process in smaller batches** (20-50 businesses at a time)

### Memory Management:
- Monitor RAM usage during large operations
- Restart application if memory usage becomes high
- Use CSV exports instead of keeping large datasets in memory

---

## 🔒 Security Best Practices

### API Key Security:
- Never share your `.env` file
- Don't commit `.env` to version control
- Regenerate keys if accidentally exposed
- Monitor API usage regularly

### Network Security:
- Use VPN if scraping from corporate networks
- Be respectful with request rates (built-in delays included)
- Monitor for IP blocking if making too many requests

### System Security:
- Keep Windows updated
- Use Windows Defender or reputable antivirus
- Don't run scripts from untrusted sources
- Regular system backups

---

## 📞 Getting Help

### Self-Help Resources:
1. **Run troubleshoot.bat** for automated diagnostics
2. **Check logs** in the command prompt window
3. **Review error messages** carefully
4. **Try safe mode** (restart computer with minimal programs)

### Common Error Messages:

**"ModuleNotFoundError"**
- Solution: Run `setup.bat` again or install missing package manually

**"ChromeDriver not found"**
- Solution: Update Chrome browser or run troubleshoot.bat

**"API key invalid"**
- Solution: Check your API keys in .env file

**"Connection timeout"**
- Solution: Check internet connection and firewall settings

---

## 🎯 Windows-Specific Features

### Enhanced for Windows:
- ✅ Colored console output
- ✅ Windows-specific error handling
- ✅ PowerShell and Batch script options
- ✅ Windows path handling
- ✅ Registry-aware installation
- ✅ Windows Service compatibility

### Compatibility Matrix:
| Windows Version | Status | Notes |
|----------------|---------|-------|
| Windows 11 | ✅ Fully Supported | Recommended |
| Windows 10 (2004+) | ✅ Fully Supported | Good performance |
| Windows 10 (1909-2003) | ⚠️ Limited Support | May need manual setup |
| Windows Server 2022 | ✅ Supported | Enterprise use |
| Windows Server 2019 | ✅ Supported | Enterprise use |
| Windows 8.1 | ❌ Not Supported | Upgrade recommended |
| Windows 7 | ❌ Not Supported | Upgrade required |

---

## 🚀 Ready to Start!

Once installation is complete, you can:
- 🔍 **Discover businesses** automatically using keywords
- 📧 **Extract email addresses** from websites
- 🧠 **Generate personalized emails** using AI
- 📊 **Export data** to CSV for email campaigns
- 📬 **Send emails** directly through SMTP

**Happy lead generation! 🎉**

---
*Goscraper Windows Edition | Powered by Moshi Moshi | © 2025*
