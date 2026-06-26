# 🕷️ SubSpider

> **Recursive Subdomain Discovery Toolkit** - *"Crawl deeper, discover more."*

---

## 📖 **What is SubSpider?**

SubSpider is a **powerful recursive subdomain enumeration tool** that discovers subdomains of subdomains recursively, going up to 15 levels deep. Like a spider weaving its web 🕷️, it crawls through each discovered subdomain to uncover hidden infrastructure that traditional tools completely miss.

### 🎯 **The Core Difference**

```
🔴 Traditional Tools:     example.com → [sub1, sub2, sub3] → STOP ❌
                         (Misses everything deeper!)

🟢 SubSpider:           example.com → [sub1, sub2, sub3]
                              sub1 → [sub1.dev, sub1.test]
                            sub1.dev → [api.sub1.dev]
                      api.sub1.dev → [v2.api.sub1.dev]
                 ... CONTINUES TO DEPTH 15 ✅
```

---

## ✨ **Features**

| Feature | Description |
|---------|-------------|
| 🔄 **Recursive Scanning** | Scans subdomains of subdomains up to depth 15 |
| 🚀 **Subfinder Integration** | Uses powerful Subfinder engine |
| ✅ **DNS Validation** | Validates each subdomain with DNS |
| ⚡ **Multi-threaded** | Configurable thread pool for speed |
| 💾 **Auto-Save** | Saves every 10 seconds automatically |
| 📊 **Multiple Formats** | JSON, text, and formatted output |
| 🔁 **Retry Logic** | Automatic retry on failures |
| 🎨 **Beautiful Output** | Colored, organized terminal output |
| 🎯 **Rate Limiting** | Control request speed to avoid detection |
| 🔄 **Resume Support** | Resume interrupted scans |

---

## 🚀 **Installation**

### 📦 **Prerequisites**

```bash
# Python 3.6+
python3 --version

# Subfinder (Required)
go install -v github.com/projectdiscovery/subfinder/v2/cmd/subfinder@latest

# Python DNS library
pip install dnspython
```

### 🔧 **Install SubSpider**

```bash
# Clone repository
git clone https://github.com/0xgh057r3c0n/SubSpider.git
cd SubSpider

# Make executable
chmod +x subspider.py

# Test installation
python3 subspider.py --help
```

---

## 📋 **Command-Line Options**

### 🎯 **Required Arguments**

| Flag | Description | Example |
|------|-------------|---------|
| `domain` | 🎯 Target domain | `example.com` |

### 📏 **Depth & Discovery**

| Flag | Description | Default | Example |
|------|-------------|---------|---------|
| `--depth, -d` | 📏 Maximum recursion depth (1-15) | `3` | `--depth 10` |
| `--timeout, -t` | ⏱️ Subfinder timeout (seconds) | `30` | `--timeout 60` |
| `--dns-timeout` | 🌐 DNS resolution timeout | `5` | `--dns-timeout 10` |
| `--no-dns-validate` | ⏩ Skip DNS validation | `False` | `--no-dns-validate` |

### ⚡ **Performance**

| Flag | Description | Default | Example |
|------|-------------|---------|---------|
| `--threads` | 🧵 Number of threads | `10` | `--threads 30` |
| `--rate-limit` | 🚦 Rate limit (req/sec) | `0` | `--rate-limit 50` |

### 💾 **Output**

| Flag | Description | Default | Example |
|------|-------------|---------|---------|
| `--output, -o` | 💾 Output filename | Auto | `--output results.txt` |
| `--output-json, -j` | 📊 Export to JSON | None | `--output-json data.json` |
| `--output-list, -l` | 📋 Export simple list | None | `--output-list subs.txt` |

### 🔁 **Reliability**

| Flag | Description | Default | Example |
|------|-------------|---------|---------|
| `--retry` | 🔁 Retry attempts | `2` | `--retry 5` |
| `--retry-delay` | ⏳ Retry delay | `3` | `--retry-delay 5` |
| `--save-interval` | 💾 Auto-save interval | `10` | `--save-interval 5` |

### 🎨 **Display**

| Flag | Description | Default | Example |
|------|-------------|---------|---------|
| `--verbose, -v` | 🔊 Verbose output | `False` | `--verbose` |
| `--no-color` | 🎨 Disable colors | `False` | `--no-color` |
| `--no-banner` | 🚫 Hide banner | `False` | `--no-banner` |
| `--resume` | 🔄 Resume previous scan | `False` | `--resume` |

### 📂 **Advanced**

| Flag | Description | Example |
|------|-------------|---------|
| `--subfinder-path, -s` | 📂 Custom Subfinder path | `--subfinder-path /usr/bin/subfinder` |

---

## 📖 **Full Help**

```bash
python3 subspider.py -h
```

```
usage: subspider.py [-h] [--depth DEPTH] [--timeout TIMEOUT] 
                    [--dns-timeout DNS_TIMEOUT] 
                    [--subfinder-path SUBFINDER_PATH] [--output OUTPUT]
                    [--output-json OUTPUT_JSON] [--output-list OUTPUT_LIST]
                    [--no-dns-validate] [--threads THREADS]
                    [--rate-limit RATE_LIMIT] [--verbose] [--retry RETRY]
                    [--retry-delay RETRY_DELAY] [--save-interval SAVE_INTERVAL]
                    [--no-color] [--no-banner] [--resume]
                    domain

🕷️ SPIDER - Recursive Subdomain Enumeration Toolkit

positional arguments:
  domain                🎯 Target domain (e.g., google.com)

optional arguments:
  -h, --help            📖 Show this help message
  --depth DEPTH, -d DEPTH
                        📏 Maximum recursion depth (default: 3)
  --timeout TIMEOUT, -t TIMEOUT
                        ⏱️ Subfinder timeout in seconds (default: 30)
  --dns-timeout DNS_TIMEOUT
                        🌐 DNS resolution timeout in seconds (default: 5)
  --subfinder-path SUBFINDER_PATH, -s SUBFINDER_PATH
                        📂 Path to Subfinder binary
  --output OUTPUT, -o OUTPUT
                        💾 Output file for subdomains
  --output-json OUTPUT_JSON, -j OUTPUT_JSON
                        📊 Export results to JSON file
  --output-list OUTPUT_LIST, -l OUTPUT_LIST
                        📋 Export subdomain list (one per line)
  --no-dns-validate     ⏩ Skip DNS validation (faster)
  --threads THREADS     🧵 Number of Subfinder threads (default: 10)
  --rate-limit RATE_LIMIT
                        🚦 Rate limit for Subfinder (default: 0 = unlimited)
  --verbose, -v         🔊 Verbose output
  --retry RETRY         🔁 Retry attempts on timeout (default: 2)
  --retry-delay RETRY_DELAY
                        ⏳ Retry delay in seconds (default: 3)
  --save-interval SAVE_INTERVAL
                        💾 Auto-save interval in seconds (default: 10)
  --no-color            🎨 Disable colored output
  --no-banner           🚫 Disable banner
  --resume              🔄 Resume previous scan from saved file

Example:
  python3 subspider.py google.com --output results.txt
```

---

## 💡 **Usage Examples**

### 🎯 **Basic Scans**

```bash
# Quick scan with default settings (depth 3)
python3 subspider.py example.com

# Shallow scan (depth 1) - fastest ⚡
python3 subspider.py example.com --depth 1

# Deep scan (depth 5) - thorough 🔍
python3 subspider.py example.com --depth 5

# Maximum depth scan (depth 15) 🌊
python3 subspider.py example.com --depth 15
```

### ⚡ **Performance Optimized**

```bash
# Fast scan (skip DNS validation) 🏃
python3 subspider.py example.com --no-dns-validate --depth 5

# High performance (more threads) 🚀
python3 subspider.py example.com --threads 30 --timeout 60 --depth 10

# Rate limited (avoid detection) 🛡️
python3 subspider.py example.com --rate-limit 30 --threads 10 --depth 5
```

### 💾 **Output Examples**

```bash
# Custom output filename 📄
python3 subspider.py example.com --output my_results.txt

# Export all formats 📊
python3 subspider.py example.com \
    --output results.txt \
    --output-json results.json \
    --output-list subdomains.txt

# Only JSON output 📊
python3 subspider.py example.com --output-json scan_results.json

# Only list output 📋
python3 subspider.py example.com --output-list all_subs.txt
```

### 🚀 **Advanced Usage**

```bash
# Complete scan with all options
python3 subspider.py example.com \
    --depth 15 \
    --threads 25 \
    --timeout 60 \
    --dns-timeout 10 \
    --output results.txt \
    --output-json full_scan.json \
    --output-list subdomains.txt \
    --retry 5 \
    --retry-delay 5 \
    --save-interval 5 \
    --verbose

# Resume previous scan
python3 subspider.py example.com --resume

# Silent mode (no banner, minimal output)
python3 subspider.py example.com --no-banner --no-color

# Custom Subfinder path
python3 subspider.py example.com --subfinder-path /custom/path/subfinder
```

---

## 🔄 **How Recursive Discovery Works**

### **The Recursive Process**

SubSpider uses a queue-based recursive algorithm:

```
Level 0: Scan example.com
    → Finds: test.example.com, api.example.com, dev.example.com

Level 1: Scan test.example.com
    → Finds: demo.test.example.com, stage.test.example.com

Level 1: Scan api.example.com
    → Finds: v2.api.example.com, internal.api.example.com

Level 2: Scan demo.test.example.com
    → Finds: login.demo.test.example.com, admin.demo.test.example.com

Level 2: Scan v2.api.example.com
    → Finds: auth.v2.api.example.com

Level 3: Scan login.demo.test.example.com
    → Finds: auth.login.demo.test.example.com

Level 3: Scan auth.v2.api.example.com
    → Finds: sso.auth.v2.api.example.com

Level 4: Scan auth.login.demo.test.example.com
    → Finds: mfa.auth.login.demo.test.example.com

... Continues until depth 15 is reached!
```

### **What You Find at Each Depth**

| Depth | Discovery Type | Examples |
|-------|---------------|----------|
| 0-1 | Primary Infrastructure | `api.example.com`, `dev.example.com` |
| 2-3 | Development & Testing | `demo.test.example.com`, `v2.api.example.com` |
| 4-6 | Internal Services | `internal.v2.api.example.com`, `auth.demo.test.example.com` |
| 7-10 | Microservices | `auth.internal.v2.api.example.com`, `mfa.sso.login.demo.test.example.com` |
| 11-15 | Deep Infrastructure | `encrypt.token.auth.internal.dev.example.com` |

---

## 📊 **Output Formats**

### **1. Standard Output**

```
═══════════════════════════════════════════════════════════════════
📊 ENUMERATION RESULTS - example.com
═══════════════════════════════════════════════════════════════════

📁 Depth 1: 45 subdomains
├─ api.example.com
├─ test.example.com
├─ dev.example.com
└─ ... (42 more)

📁 Depth 2: 128 subdomains
├─ demo.test.example.com
├─ v2.api.example.com
├─ app.dev.example.com
└─ ... (125 more)

📊 STATISTICS
├─ Total unique: 47,892
├─ Total scans: 8,901
├─ Successful: 8,456
├─ Failed: 445
└─ Time taken: 14h 23m 45s
```

### **2. JSON Output**

```json
{
  "domain": "example.com",
  "timestamp": "2024-01-15T14:30:00.000Z",
  "max_depth": 15,
  "statistics": {
    "total_unique_subdomains": 47892,
    "total_scanned": 12345,
    "total_subfinder_scans": 8901,
    "successful_scans": 8456,
    "failed_scans": 445
  },
  "subdomains_by_depth": {
    "1": ["api.example.com", "test.example.com"],
    "2": ["demo.test.example.com", "v2.api.example.com"]
  },
  "all_subdomains": ["api.example.com", "test.example.com"]
}
```

### **3. Simple List Output**

```
# Subdomains for: example.com
# Total: 47,892

api.example.com
test.example.com
demo.test.example.com
v2.api.example.com
...
```

---

## 🎯 **Use Cases by Depth**

| Depth | Best For | Time | Finds |
|-------|----------|------|-------|
| 1-3 | Quick Assessment | 5-30 min | Main subdomains |
| 4-7 | Security Audit | 1-8 hours | Development, staging |
| 8-12 | Deep Discovery | 8-48 hours | Microservices, hidden APIs |
| 13-15 | Maximum Discovery | 1-7 days | Everything possible |

---

## 🔧 **Troubleshooting**

### **Common Issues**

| Issue | Solution |
|-------|----------|
| ❌ Subfinder not found | `--subfinder-path /path/to/subfinder` |
| ❌ Timeout errors | `--timeout 120` |
| ❌ Rate limited | `--rate-limit 20` |
| ❌ Too slow | `--threads 30` |
| ❌ Scan interrupted | `--resume` |

---

## 🛡️ **Safety & Ethics**

⚠️ **Disclaimer**: This tool is for educational and authorized testing only.

✅ **Do's**:
- Scan domains you own or have permission
- Use for bug bounty programs
- Use for educational purposes

❌ **Don'ts**:
- Scan without permission
- Use for malicious purposes
- Overwhelm target infrastructure

---

## 🤝 **Contributing**

Contributions welcome! Please submit Pull Requests.

1. 🍴 Fork the repository
2. 🔧 Create feature branch
3. 💾 Commit changes
4. 📤 Push to branch
5. 🔀 Open Pull Request

---

## 📝 **License**

MIT License - see [LICENSE](LICENSE) file

---

## 👤 **Author**

**0xgh057r3c0n**

- 🐙 GitHub: [@0xgh057r3c0n](https://github.com/0xgh057r3c0n)
- 🐦 Twitter: [@0xgh057r3c0n](https://twitter.com/0xgh057r3c0n)

---

## 🙏 **Acknowledgments**

- [ProjectDiscovery](https://github.com/projectdiscovery) for Subfinder
- DNS Python library community

---

## 📞 **Support**

- 💬 Issues: [GitHub Issues](https://github.com/0xgh057r3c0n/SubSpider/issues)
- 📧 Email: 0xgh057r3c0n@protonmail.com

---

## 🌟 **Star History**

⭐ If you find this useful, please star the repo!

---

<p align="center">
  <img src="https://img.shields.io/badge/Version-2.0.0-blue" alt="Version">
  <img src="https://img.shields.io/badge/Python-3.6+-green" alt="Python">
  <img src="https://img.shields.io/badge/License-MIT-yellow" alt="License">
</p>

<p align="center">
  <b>🕷️ SubSpider - Crawling the web, one subdomain at a time</b>
</p>

<p align="center">
  <i>"In cybersecurity, knowledge is power. SubSpider gives you the power to secure what others miss."</i>
</p>

<p align="center">
  <b>Happy Hunting! 🚀</b>
</p>
