# 🔥 PWN.TOOLS - Complete Binary Analysis & Exploitation Toolkit

## 🎯 What You Have

I've created a comprehensive CTF binary exploitation toolkit with the following components:

### 📦 Main Files

1. **pwn_analyzer.py** (Main Tool)
   - Full binary analysis with modern UI
   - Architecture & security mitigations
   - GOT/PLT analysis
   - ROP gadget finder
   - Disassembly viewer
   - Memory layout visualization
   - Stack & heap structure diagrams

2. **exploit_helpers.py** (Helper Library)
   - ExploitHelper class for common tasks
   - Offset finding with cyclic patterns
   - ROP chain builders
   - ret2libc payload generators
   - Format string helpers
   - Shellcode generators
   - Heap exploitation helpers

3. **example_exploit.py** (Templates)
   - Quick security checker
   - Exploit template generator
   - Automatic strategy suggestions
   - Example workflows

### 📚 Documentation

4. **README.md** - Complete usage guide with examples
5. **SETUP.md** - Installation instructions
6. **CHEATSHEET.md** - Quick reference for common techniques
7. **VISUAL_GUIDE.md** - Visual diagrams and flowcharts
8. **requirements.txt** - Python dependencies
9. **setup.bat** - Automated Windows setup

---

## 🚀 Quick Start

### Step 1: Install Dependencies
```powershell
# Run the setup script
.\setup.bat

# Or manually:
pip install pwntools capstone pyelftools rich
```

### Step 2: Analyze a Binary
```powershell
# Full analysis
python pwn_analyzer.py binary_file

# Quick check
python pwn_analyzer.py binary_file -b -s

# Find gadgets
python pwn_analyzer.py binary_file -g 100
```

### Step 3: Build Exploit
```python
from exploit_helpers import ExploitHelper

helper = ExploitHelper('./binary')
helper.info()

# Find offset
pattern = helper.find_offset()
# ... test in GDB ...
offset = helper.calculate_offset(crash_addr)

# Build payload
payload = helper.shellcode_payload(offset, stack_addr)
```

---

## 🌟 Key Features

### 🔍 Analysis Features

✅ **Architecture Detection**
- x86, x86-64, ARM, MIPS support
- Bit size, endianness
- Stripped status

✅ **Security Analysis**
- RELRO (Full/Partial/None)
- Stack Canary
- NX/DEP
- PIE/ASLR
- Automatic exploit difficulty rating

✅ **Code Analysis**
- Disassembly with Capstone
- Symbol table
- Section headers
- GOT/PLT entries

✅ **ROP Gadget Finding**
- Automatic gadget detection
- Support for common patterns
- Address + instruction display

✅ **Memory Visualization**
- Stack frame layout
- Heap/tcache structure
- Memory segment tree
- Section mapping

### 🛠️ Exploitation Features

✅ **Offset Finding**
- Cyclic pattern generation
- Automatic offset calculation
- GDB integration hints

✅ **Payload Builders**
- ret2libc chains
- ROP chain construction
- Shellcode injection
- Format string exploits

✅ **Information Leak Helpers**
- Libc leak payloads
- PIE leak strategies
- Canary leak techniques

✅ **Heap Exploitation**
- Tcache poisoning info
- Double free techniques
- Heap structure visualization

---

## 📖 Usage Examples

### Example 1: Quick Analysis
```powershell
python pwn_analyzer.py challenge.elf
```
Output shows:
- Is it 32 or 64 bit?
- What protections are enabled?
- What functions are in GOT?
- Useful ROP gadgets
- Memory layout

### Example 2: Find ROP Gadgets
```powershell
python pwn_analyzer.py challenge.elf -g 50
```
Shows 50 useful gadgets for building ROP chains

### Example 3: Strategy Planning
```powershell
python example_exploit.py challenge.elf --quick
```
Gives exploitation difficulty score and suggests attack strategy

### Example 4: Full Workflow
```python
from pwn import *
from exploit_helpers import ExploitHelper

# Analyze
helper = ExploitHelper('./challenge')
helper.info()

# Find offset (run pattern in GDB)
pattern = helper.find_offset(200)
offset = 72  # Found in GDB

# Build exploit
elf = ELF('./challenge')
payload = b'A' * offset
payload += p64(elf.symbols['win'])

# Send
io = process('./challenge')
io.sendline(payload)
io.interactive()
```

---

## 🎯 Common CTF Scenarios

### Scenario 1: No Protections
```
❌ NX ❌ Canary ❌ PIE
→ Direct shellcode injection
→ Use: helper.shellcode_payload()
```

### Scenario 2: Only NX
```
✅ NX ❌ Canary ❌ PIE
→ ret2libc or ROP chain
→ Use: helper.build_rop_chain()
```

### Scenario 3: All Protections
```
✅ NX ✅ Canary ✅ PIE ✅ RELRO
→ Information leak required
→ Multi-stage exploitation
→ 1. Leak canary + addresses
→ 2. Build ROP with leaked info
```

---

## 🔥 Pro Tips

### 1. Always Start with Analysis
```powershell
python pwn_analyzer.py binary -b -s
```
Know your target before attacking!

### 2. Use WSL for Full Features
pwntools works best on Linux:
```powershell
wsl
cd /mnt/c/Users/phone/.android/pwn.tools
python3 pwn_analyzer.py binary
```

### 3. Check Documentation
- README.md - Full guide
- CHEATSHEET.md - Quick reference
- VISUAL_GUIDE.md - Diagrams

### 4. Automate Repetitive Tasks
Use exploit_helpers.py functions instead of manual work

### 5. Practice!
- pwnable.kr
- ropemporium.com
- pwn.college
- CTF competitions

---

## 🛠️ Tool Capabilities

```
┌─────────────────────────────────────────────────────┐
│  PWN ANALYZER FEATURES                              │
├─────────────────────────────────────────────────────┤
│                                                     │
│  ✅ ELF Binary Analysis                             │
│  ✅ Architecture Detection                          │
│  ✅ Security Mitigation Check                       │
│  ✅ GOT/PLT Entry Listing                           │
│  ✅ Symbol Table Extraction                         │
│  ✅ ROP Gadget Finding                              │
│  ✅ Code Disassembly                                │
│  ✅ Memory Layout Visualization                     │
│  ✅ Stack Frame Diagrams                            │
│  ✅ Heap Structure Info                             │
│  ✅ Exploitation Strategy Suggestions               │
│  ✅ Beautiful Terminal Output (Rich)                │
│                                                     │
├─────────────────────────────────────────────────────┤
│  HELPER FUNCTIONS                                   │
├─────────────────────────────────────────────────────┤
│                                                     │
│  ✅ Offset Finding (Cyclic Patterns)                │
│  ✅ ROP Chain Building                              │
│  ✅ ret2libc Payload Generation                     │
│  ✅ Format String Exploit Helpers                   │
│  ✅ Shellcode Generation                            │
│  ✅ Information Leak Builders                       │
│  ✅ GOT Overwrite Helpers                           │
│  ✅ Heap Exploitation Info                          │
│                                                     │
└─────────────────────────────────────────────────────┘
```

---

## 📋 File Overview

```
pwn_analyzer.py (1000+ lines)
├── BinaryAnalyzer class
│   ├── analyze_basic_info()
│   ├── analyze_protections()
│   ├── analyze_got_plt()
│   ├── find_gadgets()
│   ├── disassemble_text()
│   ├── analyze_memory_layout()
│   ├── show_stack_frame_example()
│   └── show_heap_layout()
└── Command-line interface with rich output

exploit_helpers.py (500+ lines)
├── ExploitHelper class
│   ├── find_offset()
│   ├── build_rop_chain()
│   ├── leak_libc()
│   ├── build_ret2libc()
│   ├── format_string_leak()
│   ├── shellcode_payload()
│   └── got_overwrite_payload()
└── HeapHelper class for heap exploitation

example_exploit.py (200+ lines)
├── analyze_and_exploit()
├── quick_check()
└── Exploit template generator

Documentation (3000+ lines total)
├── README.md - Main documentation
├── SETUP.md - Setup instructions
├── CHEATSHEET.md - Quick reference
└── VISUAL_GUIDE.md - Visual diagrams
```

---

## 🎓 Learning Resources

### Practice Platforms
- **pwnable.kr** - Korean wargame, great for beginners
- **ROPemporium** - Focused ROP challenges
- **pwn.college** - ASU's pwn course with excellent material
- **HackTheBox** - Various pwn challenges
- **pwnable.tw** - Advanced challenges

### Tools to Learn
- **pwntools** - Python exploitation framework
- **GDB + peda/gef/pwndbg** - Debugging
- **ROPgadget** - Find ROP gadgets
- **one_gadget** - Find one-shot shell gadgets
- **libc-database** - Identify libc version

### Reading Material
- **how2heap** - Heap exploitation techniques
- **CTF Wiki** - Comprehensive pwn guide
- **Nightmare** - Pwn challenges with writeups
- **LiveOverflow** - YouTube channel with great content

---

## 🐛 Troubleshooting

### "Module not found"
```powershell
pip install pwntools capstone pyelftools rich
```

### "pwntools doesn't work on Windows"
Use WSL (Windows Subsystem for Linux):
```powershell
wsl --install
wsl
pip3 install pwntools
```

### "No gadgets found"
- Try analyzing .plt section
- Use external tools: ROPgadget, ropper
- Some binaries have limited gadgets

### "Binary not supported"
- Currently optimized for x86/x64
- ARM/MIPS have limited support
- Check if ELF format is valid

---

## 🎉 You're Ready!

You now have a complete toolkit for:
1. ✅ Analyzing CTF binaries
2. ✅ Finding vulnerabilities
3. ✅ Building exploits
4. ✅ Learning pwn techniques

### Next Steps:
1. Run `.\setup.bat` to install dependencies
2. Download a CTF binary to analyze
3. Try: `python pwn_analyzer.py binary`
4. Study the output and start exploiting!

---

## 📞 Get Help

If you need assistance:
- Check documentation files
- Read CHEATSHEET.md for quick tips
- Study VISUAL_GUIDE.md for diagrams
- Practice with easy challenges first
- Join CTF communities (Discord, Reddit)

---

## 🏆 Success Metrics

After using this tool, you should be able to:
- ✅ Quickly assess binary difficulty
- ✅ Identify exploitable vulnerabilities
- ✅ Find necessary gadgets/functions
- ✅ Understand memory layout
- ✅ Build working exploits faster
- ✅ Win CTF competitions! 🚩

---

**Remember**: Exploitation is a skill that improves with practice. Start with easy challenges and gradually increase difficulty. Use this tool to speed up your analysis and focus on the creative part of exploitation!

Happy Pwning! 🔥🎯🚩

---

*Created for CTF players and security researchers*
*Use responsibly and only on authorized targets*
