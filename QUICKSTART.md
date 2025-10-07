# ⚡ Quick Start - Get Pwning in 5 Minutes!

## 🚀 Setup (1 minute)

```bash
# Install dependencies
pip install pwntools capstone pyelftools rich

# Or use the setup script
.\setup.bat  # Windows
# or
pip install -r requirements.txt  # Linux/Mac
```

## 🎯 Your First Exploit (4 minutes)

### Step 1: Get a Binary (30 seconds)
```bash
# Download a challenge or use your own
wget http://pwnable.kr/bin/bof
chmod +x bof
```

### Step 2: AI Analysis (1 minute)
```bash
python pwn_analyzer.py bof --ai
```

**AI will:**
- ✅ Analyze the binary
- ✅ Detect vulnerabilities
- ✅ Suggest best strategy
- ✅ Generate exploit template

**Press 'y' when asked to generate template!**

### Step 3: Find Missing Values (2 minutes)
```bash
# Find stack offset
python pwn_analyzer.py bof --stack main
# Output: Buffer overflow offset to return address: ~72 bytes

# Find ROP gadgets
python pwn_analyzer.py bof -g 30
# Output: 0x401234 pop rdi; ret
```

### Step 4: Edit & Exploit (30 seconds)
```bash
# Edit the generated exploit
vim exploit_generated.py

# Update these lines:
OFFSET = 72  # From step 3
pop_rdi = 0x401234  # From step 3
ret = 0x401240  # From step 3

# Run it!
python exploit_generated.py
# 🚩 FLAG!
```

---

## 🎓 Common Commands

```bash
# Quick security check
python pwn_analyzer.py binary -s

# AI exploit generation
python pwn_analyzer.py binary --ai

# Find stack offset
python pwn_analyzer.py binary --stack vuln

# Find ROP gadgets
python pwn_analyzer.py binary -g 50

# Complete analysis
python pwn_analyzer.py binary
```

---

## 💡 Tips for Success

1. **Always start with AI**: `--ai` flag gives you a head start
2. **Use `--stack` for offsets**: No more guessing with cyclic patterns
3. **Get more gadgets with `-g 100`**: More options = easier exploit
4. **Read the comments**: AI-generated exploits teach you!
5. **Test locally first**: Always test before remote

---

## 🐛 Quick Fixes

**Problem:** "Module not found"
```bash
pip install pwntools capstone pyelftools rich
```

**Problem:** "File not found"
```bash
# Use full path
python pwn_analyzer.py /full/path/to/binary
```

**Problem:** "No gadgets found"
```bash
# Try finding more
python pwn_analyzer.py binary -g 100
```

**Problem:** "Exploit doesn't work"
```bash
# Check you filled in the TODOs:
# - OFFSET
# - pop_rdi
# - ret
# - Other gadgets
```

---

## 📚 Next Steps

### Beginner Path
1. ✅ Run tool on simple binaries
2. ✅ Generate exploits with `--ai`
3. ✅ Practice on pwnable.kr
4. ✅ Read CHEATSHEET.md

### Intermediate Path  
1. ✅ Analyze complex binaries
2. ✅ Build manual exploits
3. ✅ Complete ROPemporium
4. ✅ Read VISUAL_GUIDE.md

### Advanced Path
1. ✅ Multi-stage exploitation
2. ✅ Custom ROP chains
3. ✅ Win CTF competitions
4. ✅ Read all documentation

---

## 🏆 Example Success

```bash
$ python pwn_analyzer.py challenge --ai
🤖 AI Assistant: Analyzing binary...
Recommended Approach: ret2libc
✅ Exploit template saved to: exploit_generated.py

$ python pwn_analyzer.py challenge --stack vuln
💡 Buffer overflow offset: ~64 bytes

$ python pwn_analyzer.py challenge -g 30
🔗 Found gadgets:
0x401234    pop rdi; ret

$ vim exploit_generated.py
# Update OFFSET=64, pop_rdi=0x401234

$ python exploit_generated.py REMOTE
[+] Opening connection to target:1337
[*] Switching to interactive mode
$ cat flag.txt
FLAG{pwned_with_ai_assistant!}
🚩 SUCCESS!
```

---

## 🎉 You're Ready!

You now know how to:
- ✅ Analyze binaries
- ✅ Generate exploits with AI
- ✅ Find offsets and gadgets
- ✅ Edit and test exploits
- ✅ Win CTF challenges!

**Time to practice!** 🔥

### Practice Sites:
- **pwnable.kr** - Start here (beginner friendly)
- **ROPemporium** - ROP practice
- **pwn.college** - University-level course
- **CTFtime.org** - Find competitions

---

## 📖 Documentation

- **AI_GUIDE.md** - Complete AI features
- **CHEATSHEET.md** - Quick reference
- **VISUAL_GUIDE.md** - Diagrams
- **README.md** - Full manual

---

**Happy Pwning! 🚀🎯🚩**

*From zero to hero in 5 minutes!*
