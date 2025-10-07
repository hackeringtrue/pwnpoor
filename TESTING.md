# 🎯 Quick Test Guide

## Testing the Improved Features

### Test 1: Symbol Resolution in Disassembly

**Command:**
```bash
python pwn_analyzer.py your_binary -d 30
```

**What to Look For:**
- Function calls should show target names: `call 0x401030 <puts@plt>`
- Jump targets resolved where possible
- Function starts marked with `function_name:`

---

### Test 2: Stack Frame Analysis

**Command:**
```bash
python pwn_analyzer.py your_binary --stack main
```

**What to Look For:**
```
📚 Stack Frame Analysis for 'main'
Function Address: 0x...

┌─────────────────────────────────────┐
│ Saved RBP/EBP (8 bytes)            │  ← Frame Pointer
├─────────────────────────────────────┤
│ Return Address (8 bytes)           │  🎯 PWN TARGET!
├─────────────────────────────────────┤
│ Local Variables (XX bytes)         │  ← Stack Space
└─────────────────────────────────────┘

Stack Frame Summary:
  • Stack Allocation: XX bytes
  • Frame Pointer: Yes/No
  • Saved Registers: N
  • Stack Canary: Enabled/Disabled

💡 Exploitation Tip:
  Buffer overflow offset to return address: ~XX bytes
```

---

### Test 3: Improved Gadget Search

**Command:**
```bash
python pwn_analyzer.py your_binary -g 30
```

**What to Look For:**
- More gadgets found than before
- Useful gadgets appear first (pop rdi, pop rsi, syscall)
- Clean formatting without duplicates
- Gadgets from multiple sections (.text, .plt, etc.)

**Expected Output:**
```
🔗 ROP Gadgets
┌──────────────────┬────────────────────────┐
│ 0x401234         │ pop rdi; ret           │
│ 0x401236         │ pop rsi; pop r15; ret  │
│ 0x401240         │ ret                    │
│ ...              │ ...                    │
└──────────────────┴────────────────────────┘
```

---

### Test 4: Function-Specific Analysis

**Command:**
```bash
# Try to find 'vuln' function
python pwn_analyzer.py your_binary --func vuln
```

**If no 'vuln' function, try:**
```bash
python pwn_analyzer.py your_binary --func main
```

**What to Look For:**
- Stack frame analysis for the specific function
- Complete disassembly of the function (stops at ret)
- Resolved symbols in the disassembly
- Exploitation tips specific to that function

---

### Test 5: Full Analysis

**Command:**
```bash
python pwn_analyzer.py your_binary
```

**What to Look For:**
- Automatically detects and analyzes main vulnerable function
- All sections with improved formatting
- GOT/PLT with symbol resolution
- Better gadget list
- Function-specific stack layout
- Everything in one comprehensive report

---

## 📋 Comparison Test

### Before vs After

**Before (old version):**
```
call 0x401030
jmp 0x401234
```

**After (new version):**
```
call 0x401030 <gets@plt>
jmp 0x401234 <vuln>
```

---

## 🐛 If Something Doesn't Work

### Issue: "Function not found"
**Solution:** Check available functions first:
```bash
python pwn_analyzer.py binary --got
```

### Issue: "No gadgets found"
**Possible Causes:**
- Binary is very small
- Statically linked (use `-g 100` for more results)
- Try: `python pwn_analyzer.py binary -g 100`

### Issue: "Symbol resolution not working"
**Check:**
- Binary not stripped: symbols need to exist
- For stripped binaries, only PLT/GOT will show symbols

---

## ✅ Quick Verification Checklist

Run these commands to verify all improvements:

```bash
# 1. Check symbol resolution
python pwn_analyzer.py binary -d 20

# 2. Check stack analysis
python pwn_analyzer.py binary --stack main

# 3. Check gadget improvements
python pwn_analyzer.py binary -g 30

# 4. Check function analysis
python pwn_analyzer.py binary --func main

# 5. Full test
python pwn_analyzer.py binary
```

If all commands run without errors and show the expected features, the tool is working correctly!

---

## 📊 Expected Performance

- **Disassembly:** ~2-3 seconds for 100 instructions
- **Gadget Search:** ~5-10 seconds for 30-50 gadgets
- **Stack Analysis:** ~1-2 seconds per function
- **Full Analysis:** ~10-15 seconds

---

## 🎉 Success Indicators

You'll know it's working when you see:

1. ✅ Function names in `call` instructions
2. ✅ Actual byte counts in stack layouts
3. ✅ Many more gadgets than before
4. ✅ Exploitation offset calculations
5. ✅ Clean, organized output with colors

---

Happy Testing! 🔥

If you encounter any issues, check:
1. Python dependencies installed (pwntools, capstone, pyelftools, rich)
2. Binary file is valid ELF format
3. You have read permissions on the binary
