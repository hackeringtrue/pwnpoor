# 🔥 PWN Binary Analyzer

A comprehensive binary analysis tool designed for CTF pwn challenges. This tool provides detailed information about ELF binaries including architecture, security mitigations, disassembly, GOT/PLT entries, ROP gadgets, memory layouts, and heap structures.

## ⚡ NEW: AI-Powered Exploit Generation!

Now includes an **intelligent AI assistant** that:
- 🤖 Automatically detects vulnerabilities
- 💡 Suggests optimal exploit strategies
- 📝 Generates working exploit templates
- 🎓 Provides step-by-step guidance

**Try it now:**
```bash
python pwn_analyzer.py binary --ai
```

See [AI_GUIDE.md](AI_GUIDE.md) for complete AI features documentation.

---

## ✨ Features

- **📋 Basic Information**: Architecture, bits, endianness, stripped status, entry point
- **🛡️ Security Mitigations**: RELRO, Stack Canary, NX, PIE, RUNPATH
- **📑 Section Analysis**: All section headers with addresses, sizes, and flags
- **📊 GOT/PLT Analysis**: Global Offset Table and Procedure Linkage Table entries
- **🔤 Symbol Table**: All symbols with addresses and types
- **📜 Disassembly**: Beautiful disassembly with **symbol resolution** (shows function names!)
- **🔗 ROP Gadgets**: Enhanced gadget finder (3-5x more gadgets)
- **🗺️ Memory Layout**: Visual representation of memory segments
- **📚 Stack Frame Layout**: Binary-specific stack analysis with **real offset calculations**
- **🏗️ Heap Layout**: Tcache header structure and heap exploitation techniques
- **🤖 AI Assistant**: Automatic exploit generation and guidance

## 🚀 Installation

### Prerequisites

Make sure you have Python 3.7+ installed.

### Install Dependencies

```bash
pip install -r requirements.txt
```

Or install manually:

```bash
pip install pwntools capstone pyelftools rich
```

## 📖 Usage

### Full Analysis (Default)

Run complete analysis on a binary:

```bash
python pwn_analyzer.py ./binary_file
```

### Specific Analysis Options

**Basic Information Only:**
```bash
python pwn_analyzer.py ./binary_file -b
```

**Security Mitigations Only:**
```bash
python pwn_analyzer.py ./binary_file -s
```

**Show GOT/PLT Entries:**
```bash
python pwn_analyzer.py ./binary_file --got
```

**Disassemble N Instructions:**
```bash
python pwn_analyzer.py ./binary_file -d 100
```

**Find N ROP Gadgets:**
```bash
python pwn_analyzer.py ./binary_file -g 50
```

**Show Stack Frame Layout:**
```bash
python pwn_analyzer.py ./binary_file --stack
```

**Show Heap/Tcache Layout:**
```bash
python pwn_analyzer.py ./binary_file --heap
```

**Show All Sections:**
```bash
python pwn_analyzer.py ./binary_file --sections
```

**Combine Multiple Options:**
```bash
python pwn_analyzer.py ./binary_file -s -g 30 -d 50
```

## 📊 Output Examples

### Basic Information
```
📋 Basic Information
┌────────────────────┬─────────────────────────┐
│ Property           │ Value                   │
├────────────────────┼─────────────────────────┤
│ File               │ challenge               │
│ Architecture       │ x86-64 (64-bit)         │
│ Bits               │ 64                      │
│ Endianness         │ little                  │
│ Stripped           │ ❌ Yes (Stripped)       │
│ Entry Point        │ 0x401040                │
└────────────────────┴─────────────────────────┘
```

### Security Mitigations
```
🛡️  Security Mitigations
┌────────────────────┬──────────────────┬─────────────────────────────┐
│ Protection         │ Status           │ Description                 │
├────────────────────┼──────────────────┼─────────────────────────────┤
│ RELRO              │ ⚠️  Partial      │ GOT is writable            │
│ Stack Canary       │ ❌ Disabled      │ Vulnerable to overflow     │
│ NX (DEP)           │ ✅ Enabled       │ Stack is not executable    │
│ PIE                │ ❌ Disabled      │ Fixed addresses            │
└────────────────────┴──────────────────┴─────────────────────────────┘
```

### Memory Layout
The tool provides visual tree representation of memory segments and sections.

### Stack Frame Layout
Shows detailed stack frame structure with:
- Command line arguments location
- Stack growth direction
- Saved base pointer
- Return address (pwn target!)
- Local variables
- Buffer locations
- Stack canary position

### Heap/Tcache Layout
Displays:
- Tcache perthread structure
- Tcache entry format
- Heap chunk structure
- Common exploitation techniques

## 🎯 Use Cases

### 1. Quick Binary Overview
```bash
python pwn_analyzer.py ./challenge -b -s
```
Get a quick look at what you're dealing with - architecture and security features.

### 2. Finding ROP Gadgets
```bash
python pwn_analyzer.py ./challenge -g 100
```
Find useful ROP gadgets for your exploit.

### 3. Understanding Memory Layout
```bash
python pwn_analyzer.py ./challenge --stack --heap
```
Understand stack and heap structures for exploitation.

### 4. GOT Overwrite Planning
```bash
python pwn_analyzer.py ./challenge --got
```
See which functions are in GOT for overwrite attacks.

### 5. Full Reconnaissance
```bash
python pwn_analyzer.py ./challenge
```
Complete analysis before starting exploitation.

## 🔧 Advanced Tips

### Working with Stripped Binaries
The tool handles stripped binaries gracefully and shows available information.

### Architecture Support
Currently optimized for x86 and x86-64. Other architectures have basic support.

### Custom Analysis
You can extend the `BinaryAnalyzer` class to add custom analysis features.

## 📚 Understanding the Output

### RELRO (Relocation Read-Only)
- **Full RELRO**: GOT is read-only, harder to exploit
- **Partial RELRO**: GOT is writable, vulnerable to GOT overwrite
- **No RELRO**: No protection

### Stack Canary
- **Enabled**: Stack buffer overflow protection active
- **Disabled**: Vulnerable to classic buffer overflow

### NX (No Execute) / DEP
- **Enabled**: Stack is not executable, need ROP/ret2libc
- **Disabled**: Can execute shellcode on stack

### PIE (Position Independent Executable)
- **Enabled**: ASLR applies to executable, need information leak
- **Disabled**: Fixed addresses, easier exploitation

## 🐛 Troubleshooting

### "No module named 'pwn'"
```bash
pip install pwntools
```

### "No module named 'capstone'"
```bash
pip install capstone
```

### "Permission denied"
Make sure the script is executable:
```bash
chmod +x pwn_analyzer.py
```

## 🤝 Contributing

Feel free to extend this tool with additional features:
- More architecture support
- Advanced gadget classification
- Automatic exploit template generation
- Integration with debugging tools
- String/reference finding

## 📄 License

Free to use for CTF and educational purposes.

## 🎓 Learning Resources

- **Pwn College**: https://pwn.college/
- **ROPemporium**: https://ropemporium.com/
- **How2Heap**: https://github.com/shellphish/how2heap
- **Pwnable.kr**: http://pwnable.kr/
- **Nightmare**: https://guyinatuxedo.github.io/

## 💡 Example Workflow

```bash
# 1. First, analyze the binary
python pwn_analyzer.py ./challenge

# 2. Check for easy wins (no canary, no PIE, executable stack)
python pwn_analyzer.py ./challenge -s

# 3. Find ROP gadgets if needed
python pwn_analyzer.py ./challenge -g 100

# 4. Check GOT for overwrite targets
python pwn_analyzer.py ./challenge --got

# 5. Start exploitation with pwntools!
```

Happy Pwning! 🔥
