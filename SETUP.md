# PWN Binary Analyzer - Quick Start Guide

## Installation Steps

### 1. Install Python Dependencies

Open PowerShell in this directory and run:

```powershell
pip install -r requirements.txt
```

If you encounter issues, install packages individually:

```powershell
pip install pwntools
pip install capstone
pip install pyelftools
pip install rich
```

### 2. Verify Installation

```powershell
python -c "import pwn; import capstone; import elftools; import rich; print('All dependencies installed!')"
```

### 3. Test the Tool

If you have a test binary:

```powershell
python pwn_analyzer.py path\to\binary
```

### 4. Generate Test Binary (Linux)

If you're on Linux or WSL, you can create a test binary:

```bash
# Simple vulnerable program
cat > test.c << 'EOF'
#include <stdio.h>
#include <string.h>

void win() {
    system("/bin/sh");
}

void vuln() {
    char buffer[64];
    gets(buffer);
}

int main() {
    vuln();
    return 0;
}
EOF

# Compile with different protections
gcc test.c -o test_no_protections -fno-stack-protector -z execstack -no-pie
gcc test.c -o test_with_protections -fstack-protector-all -pie
gcc test.c -o test_partial -fno-stack-protector -no-pie

# Analyze them
python pwn_analyzer.py test_no_protections
```

## Common Issues

### Issue: "pip is not recognized"
**Solution:** Make sure Python is in your PATH, or use:
```powershell
python -m pip install -r requirements.txt
```

### Issue: "Microsoft Visual C++ is required"
**Solution:** Install Visual C++ Build Tools for Python packages that need compilation

### Issue: "pwntools doesn't work on Windows"
**Solution:** Use WSL (Windows Subsystem for Linux) for full pwntools functionality
```powershell
wsl --install
wsl
cd /mnt/c/Users/phone/.android/pwn.tools
pip install -r requirements.txt
python pwn_analyzer.py binary
```

## Usage Examples

### Full Analysis
```powershell
python pwn_analyzer.py binary.exe
```

### Quick Check
```powershell
python pwn_analyzer.py binary.exe -b -s
```

### Find ROP Gadgets
```powershell
python pwn_analyzer.py binary.exe -g 50
```

### Disassemble
```powershell
python pwn_analyzer.py binary.exe -d 100
```

### Memory Layouts
```powershell
python pwn_analyzer.py binary.exe --stack --heap
```

### GOT/PLT Analysis
```powershell
python pwn_analyzer.py binary.exe --got
```

## Next Steps

1. Download CTF challenge binaries from:
   - https://pwnable.kr/
   - https://ropemporium.com/
   - https://pwn.college/

2. Analyze them with this tool

3. Use the analysis to build exploits

4. Check `example_exploit.py` for exploit templates

## Advanced Usage

### Integration with GDB
```bash
# In one terminal
gdb ./binary

# In another terminal
python pwn_analyzer.py ./binary -g 100 > gadgets.txt
```

### Automation
Create a script to analyze multiple binaries:
```powershell
Get-ChildItem *.elf | ForEach-Object { python pwn_analyzer.py $_.FullName -s }
```

Happy Pwning! 🔥
