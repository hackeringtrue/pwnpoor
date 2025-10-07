# 🎉 PWN Analyzer v2.0 - Update Notes

## ✨ New Features & Improvements

### 1. 🎯 Improved Disassembly with Symbol Resolution

**Before:**
```
0x401234    e8 45 00 00 00    call 0x40127e
```

**Now:**
```
0x401234    e8 45 00 00 00    call 0x40127e <puts@plt>
```

The disassembler now automatically resolves function calls to their symbol names, making it much easier to understand the code flow!

### 2. 📚 Binary-Specific Stack Frame Analysis

**Before:** Generic stack layout example

**Now:** Actual stack analysis for YOUR binary's functions!

```bash
# Analyze main function's stack
python pwn_analyzer.py binary --stack main

# Analyze vuln function
python pwn_analyzer.py binary --stack vuln
```

**Features:**
- ✅ Shows actual stack allocation size
- ✅ Detects frame pointer usage
- ✅ Lists saved registers
- ✅ Calculates buffer overflow offset
- ✅ Shows canary position if enabled
- ✅ Provides exploitation tips

**Example Output:**
```
Stack Frame: vuln
┌─────────────────────────────────────┐
│ Saved RBP/EBP (8 bytes)             │  ← Frame Pointer
├─────────────────────────────────────┤
│ Return Address (8 bytes)            │  🎯 PWN TARGET!
├─────────────────────────────────────┤
│ Local Variables (64 bytes)          │  ← Stack Space
│ (buffers, arrays, locals)           │
└─────────────────────────────────────┘

Stack Frame Summary:
  • Stack Allocation: 64 bytes
  • Frame Pointer: Yes
  • Saved Registers: 1
  • Stack Canary: Disabled

💡 Exploitation Tip:
  Buffer overflow offset to return address: ~72 bytes
  Pattern: cyclic(92) to find exact offset
```

### 3. 🔗 Fixed & Improved Gadget Search

**Improvements:**
- ✅ Searches multiple sections (.text, .plt, .init, .fini)
- ✅ Finds more gadget types (ret, retf, ret imm16)
- ✅ Better backward disassembly algorithm
- ✅ Removes duplicates
- ✅ Prioritizes useful gadgets (pop rdi, pop rsi, syscall, etc.)
- ✅ Scores and sorts by usefulness

**Now finds gadgets like:**
```
0x401234    pop rdi; ret
0x401236    pop rsi; pop r15; ret
0x401240    pop rdx; ret
0x401245    syscall; ret
0x401250    xor eax, eax; ret
```

### 4. 🔍 Function-Specific Analysis

New `--func` option to analyze specific functions:

```bash
# Analyze and disassemble the 'vuln' function
python pwn_analyzer.py binary --func vuln

# This shows:
# - Stack frame layout for 'vuln'
# - Complete disassembly of 'vuln'
# - Exploitation tips specific to this function
```

### 5. 🗺️ Enhanced Memory Layout

- Better symbol mapping
- Function addresses clearly marked
- GOT/PLT entries properly labeled

---

## 📖 Updated Usage Examples

### Full Analysis (Auto-detects vulnerable functions)
```bash
python pwn_analyzer.py binary
```
Now automatically looks for common function names like `vuln`, `vulnerable`, `pwn`, or `main`.

### Analyze Specific Function's Stack
```bash
python pwn_analyzer.py binary --stack vuln
```

### Disassemble + Analyze Function
```bash
python pwn_analyzer.py binary --func vuln
```

### Find More Gadgets
```bash
python pwn_analyzer.py binary -g 100
```
Now finds many more useful gadgets!

### Symbol-Resolved Disassembly
```bash
python pwn_analyzer.py binary -d 50
```
All function calls now show their target names.

---

## 🎯 Practical Workflow Example

```bash
# 1. Quick security check
python pwn_analyzer.py challenge -s

Output:
🛡️ Security Mitigations
┌────────────┬──────────┬──────────────────────┐
│ RELRO      │ ⚠️ Partial │ GOT is writable     │
│ Canary     │ ❌ Disabled │ Vulnerable to overflow │
│ NX         │ ✅ Enabled  │ Stack not executable │
│ PIE        │ ❌ Disabled │ Fixed addresses      │
└────────────┴──────────┴──────────────────────┘

# 2. Analyze vulnerable function
python pwn_analyzer.py challenge --func vuln

Output:
📚 Stack Frame Analysis for 'vuln'
Function Address: 0x401152

┌─────────────────────────────────────┐
│ Return Address (8 bytes)            │  🎯 PWN TARGET!
├─────────────────────────────────────┤
│ Local Variables (64 bytes)          │  ← Stack Space
└─────────────────────────────────────┘

💡 Exploitation Tip:
  Buffer overflow offset to return address: ~64 bytes

📜 Disassembly of function 'vuln'
0x401152    push rbp
0x401153    mov rbp, rsp
0x401156    sub rsp, 0x40
0x40115a    lea rax, [rbp-0x40]
0x40115e    mov rdi, rax
0x401161    call 0x401030 <gets@plt>  ← VULNERABLE!
0x401166    leave
0x401167    ret

# 3. Find ROP gadgets
python pwn_analyzer.py challenge -g 50

Output:
🔗 ROP Gadgets
0x401234    pop rdi; ret
0x401236    pop rsi; pop r15; ret
0x401240    ret

# 4. Build exploit!
from pwn import *
elf = ELF('./challenge')
payload = b'A' * 64       # From stack analysis
payload += p64(0x401234)  # pop rdi; ret
payload += p64(next(elf.search(b'/bin/sh')))
payload += p64(elf.plt['system'])
```

---

## 🔧 Technical Improvements

### Symbol Resolution System
- Built complete symbol mapping on initialization
- Resolves addresses to symbol names instantly
- Works for: functions, PLT entries, GOT entries
- Handles both directions (addr→name, name→addr)

### Stack Frame Analysis
- Parses function prologue automatically
- Detects: `sub rsp, N` for stack allocation
- Identifies: `push rbp` and `mov rbp, rsp` for frame pointer
- Tracks all saved registers
- Calculates exact overflow offsets

### Gadget Search Algorithm
- Scans all executable sections
- Backward disassembly with multiple attempts
- Validates instruction sequences
- Scoring system for gadget usefulness
- Duplicate elimination

### Disassembly Engine
- Capstone integration with detail mode
- Symbol resolution for all branches
- Function boundary detection
- Pretty formatting with colors

---

## 🚀 Quick Command Reference

```bash
# Analysis Commands
python pwn_analyzer.py binary              # Full analysis (auto-detect function)
python pwn_analyzer.py binary -b           # Basic info only
python pwn_analyzer.py binary -s           # Security only
python pwn_analyzer.py binary --sections   # All sections

# Function Analysis
python pwn_analyzer.py binary --stack main # Stack layout for main
python pwn_analyzer.py binary --func vuln  # Complete vuln analysis

# Code Analysis
python pwn_analyzer.py binary -d 100       # Disassemble 100 instructions
python pwn_analyzer.py binary -g 50        # Find 50 gadgets
python pwn_analyzer.py binary --got        # GOT/PLT entries

# Memory
python pwn_analyzer.py binary --heap       # Heap structures
```

---

## 💡 Pro Tips

1. **Always analyze the vulnerable function specifically:**
   ```bash
   python pwn_analyzer.py binary --func vuln
   ```

2. **Use stack analysis to find exact offset:**
   - Tool calculates it for you
   - Verify with: `cyclic(calculated_offset + 20)`

3. **Gadgets are now prioritized by usefulness:**
   - pop rdi, pop rsi, pop rdx appear first
   - syscall and other useful instructions prioritized

4. **Function calls are easier to read:**
   - `call 0x401030` → `call 0x401030 <gets@plt>`
   - Understand code flow at a glance

5. **Combine options for detailed analysis:**
   ```bash
   python pwn_analyzer.py binary --func vuln -g 30
   ```

---

## 🎓 What's Next?

The tool now provides:
- ✅ Better disassembly (with symbols)
- ✅ Actual stack layouts (not just generic)
- ✅ Fixed gadget search (finds more, better organized)
- ✅ Function-specific analysis

**Use it to:**
1. Quickly understand binary structure
2. Find exact overflow offsets
3. Locate ROP gadgets
4. Plan exploitation strategy
5. Win CTF challenges! 🚩

---

## 📝 Breaking Changes

- `--stack` now accepts function name: `--stack vuln`
- Default analysis now auto-detects vulnerable functions
- Gadget output format improved (sorted by usefulness)

---

Happy Pwning with the improved tool! 🔥

The tool is now production-ready and much more useful for real CTF challenges!
