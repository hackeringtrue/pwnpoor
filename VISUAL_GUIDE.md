# 🎨 PWN Binary Analyzer - Visual Guide

## 📁 Project Structure

```
pwn.tools/
│
├── pwn_analyzer.py          # Main analysis tool ⭐
├── exploit_helpers.py       # Helper functions for exploit dev
├── example_exploit.py       # Example exploit templates
│
├── requirements.txt         # Python dependencies
├── setup.bat               # Windows setup script
│
├── README.md               # Main documentation
├── SETUP.md                # Setup instructions
├── CHEATSHEET.md           # Quick reference guide
└── VISUAL_GUIDE.md         # This file
```

---

## 🎯 Workflow Diagram

```
┌─────────────────────────────────────────────────────────────┐
│                    CTF PWN Challenge                        │
└─────────────────────────────────────────────────────────────┘
                            │
                            ▼
┌─────────────────────────────────────────────────────────────┐
│  Step 1: Initial Analysis                                   │
│  $ python pwn_analyzer.py binary                           │
│                                                             │
│  Output:                                                    │
│  • Architecture & Binary Info                               │
│  • Security Mitigations ✅❌                                │
│  • Memory Layout                                            │
└─────────────────────────────────────────────────────────────┘
                            │
                            ▼
┌─────────────────────────────────────────────────────────────┐
│  Step 2: Identify Vulnerability Type                        │
│                                                             │
│  ┌──────────────┬──────────────┬──────────────┐            │
│  │Buffer        │Format String │Heap          │            │
│  │Overflow      │              │Overflow      │            │
│  └──────────────┴──────────────┴──────────────┘            │
└─────────────────────────────────────────────────────────────┘
                            │
                            ▼
┌─────────────────────────────────────────────────────────────┐
│  Step 3: Gather Exploit Primitives                          │
│  $ python pwn_analyzer.py binary --got -g 100              │
│                                                             │
│  • GOT/PLT entries                                          │
│  • ROP gadgets                                              │
│  • Useful functions                                         │
└─────────────────────────────────────────────────────────────┘
                            │
                            ▼
┌─────────────────────────────────────────────────────────────┐
│  Step 4: Build Exploit                                      │
│  Use exploit_helpers.py & example_exploit.py               │
│                                                             │
│  • Find offset                                              │
│  • Leak addresses (if needed)                               │
│  • Craft payload                                            │
│  • Test locally                                             │
└─────────────────────────────────────────────────────────────┘
                            │
                            ▼
┌─────────────────────────────────────────────────────────────┐
│  Step 5: Get Flag! 🚩                                       │
└─────────────────────────────────────────────────────────────┘
```

---

## 🛡️ Security Mitigations Decision Tree

```
                     Binary Analysis
                           │
                           ▼
                    ┌─────────────┐
                    │  NX Enabled? │
                    └─────┬───┬───┘
                          │   │
                    NO ◄──┘   └──► YES
                     │              │
                     ▼              ▼
            ┌─────────────┐  ┌──────────────┐
            │ Shellcode   │  │ Canary       │
            │ Injection!  │  │ Enabled?     │
            └─────────────┘  └──┬───────┬───┘
                                │       │
                          NO ◄──┘       └──► YES
                           │                  │
                           ▼                  ▼
                    ┌─────────────┐    ┌─────────────┐
                    │ PIE         │    │ Need Canary │
                    │ Enabled?    │    │ Leak!       │
                    └──┬───────┬──┘    └─────────────┘
                       │       │
                 NO ◄──┘       └──► YES
                  │                   │
                  ▼                   ▼
           ┌─────────────┐     ┌─────────────┐
           │ ret2libc    │     │ Need PIE    │
           │ Direct      │     │ Leak + ROP  │
           └─────────────┘     └─────────────┘
```

---

## 🗺️ Memory Layout Visualization

### x86-64 Process Memory Layout

```
High Addresses (0x7fffffffffff)
┌────────────────────────────────┐
│        Kernel Space            │  ← Not accessible to user
│         (128 TB)               │
├────────────────────────────────┤ 0x00007fffffffffff
│                                │
│     Command Line Args          │  ← argc, argv[], envp[]
│                                │
├────────────────────────────────┤
│          STACK                 │
│     (grows downward ⬇)         │  ← Local variables, return addresses
│                                │     🎯 Buffer overflow target!
├────────────────────────────────┤
│                                │
│      Memory Mapping            │  ← Shared libraries, mmap()
│                                │
├────────────────────────────────┤
│          HEAP                  │
│      (grows upward ⬆)          │  ← malloc(), free()
│                                │     🎯 Heap overflow target!
├────────────────────────────────┤
│      .bss (uninitialized)      │  ← Uninitialized global variables
├────────────────────────────────┤
│      .data (initialized)       │  ← Initialized global variables
├────────────────────────────────┤
│      .rodata (read-only)       │  ← String literals, const
├────────────────────────────────┤
│      .text (executable)        │  ← Program code
│                                │     🔍 Gadgets here!
├────────────────────────────────┤
│      ELF Header                │
└────────────────────────────────┘ 0x0000000000400000 (typical)
Low Addresses
```

---

## 📚 Stack Frame Detailed View

```
                Higher Memory
                     ▲
                     │
    ┌────────────────────────────────┐
    │  Previous Frame's Data         │
    ├────────────────────────────────┤ ◄── Previous RBP
    │  Saved RBP                     │     (Base Pointer)
    ├────────────────────────────────┤ ◄── Current RBP points here
    │  Return Address   ← 🎯 PWN!    │     Overwrite this!
    ├────────────────────────────────┤
    │                                │
    │  Local Variable 1              │
    │                                │
    ├────────────────────────────────┤
    │  Local Variable 2              │
    ├────────────────────────────────┤
    │                                │
    │  char buffer[64]  ← OVERFLOW!  │     Fill this past boundary
    │                                │     to reach return address
    ├────────────────────────────────┤
    │  Stack Canary (if enabled)     │     Stack guard value
    │  ⚠️  Must leak to bypass        │     Crashes if modified
    ├────────────────────────────────┤ ◄── Current RSP
    │  ... (Stack grows down)        │
    └────────────────────────────────┘
                     │
                     ▼
                Lower Memory


Example Overflow:
┌────────────────────────────────────────────┐
│ buffer[64]    │ canary │ RBP │ RET ADDR    │
├───────────────┼────────┼─────┼─────────────┤
│ AAAAA...      │  ???   │ BBB │ 0xdeadbeef  │
└────────────────────────────────────────────┘
    ▲                                  ▲
    │                                  │
  Your                            Your target!
  input                      (system, win, gadgets)
```

---

## 🏗️ Heap Structure (glibc malloc)

### Tcache Structure

```
┌─────────────────────────────────────────────────────┐
│          tcache_perthread_struct                    │
│  (One per thread, ~4KB)                             │
├─────────────────────────────────────────────────────┤
│                                                     │
│  counts[0..63]: uint16_t                            │
│  ┌───┬───┬───┬───┬───┬───┬───┐                    │
│  │ 2 │ 0 │ 1 │ 7 │ 0 │ 3 │...│  ← Chunks per bin   │
│  └───┴───┴───┴───┴───┴───┴───┘                    │
│                                                     │
│  entries[0..63]: tcache_entry*                      │
│  ┌──────┬──────┬──────┬──────┬──────┐             │
│  │ 0x.. │ NULL │ 0x.. │ 0x.. │ NULL │...          │
│  └──┬───┴──────┴──┬───┴──┬───┴──────┘             │
│     │             │      │                         │
└─────┼─────────────┼──────┼─────────────────────────┘
      │             │      │
      │             │      └──────┐
      │             │             │
      ▼             ▼             ▼
   ┌────────┐   ┌────────┐   ┌────────┐
   │ Chunk  │   │ Chunk  │   │ Chunk  │
   │ Size:  │   │ Size:  │   │ Size:  │
   │ 0x20   │   │ 0x30   │   │ 0x40   │
   ├────────┤   ├────────┤   ├────────┤
   │ next ──┼──►│ next ──┼──►│ next   │─► NULL
   ├────────┤   ├────────┤   ├────────┤
   │ key    │   │ key    │   │ key    │
   └────────┘   └────────┘   └────────┘


Tcache Poisoning Attack:
1. Free chunk A (goes into tcache)
2. Overflow to overwrite A->next = target
3. malloc() returns A
4. malloc() returns target! 🎯
```

### Heap Chunk Structure

```
         Allocated Chunk               Free Chunk
┌──────────────────────────┐   ┌──────────────────────────┐
│ prev_size (if prev free) │   │ prev_size                │
├──────────────────────────┤   ├──────────────────────────┤
│ size | flags (AMP)       │   │ size | flags (AMP)       │
│  P = PREV_INUSE (0x1)    │   │  P = 0 (prev is free)    │
│  M = IS_MMAPPED (0x2)    │   │  M = 0                   │
│  A = NON_MAIN_ARENA(0x4) │   │  A = 0/1                 │
├──────────────────────────┤   ├──────────────────────────┤
│                          │   │ fd (forward pointer)     │
│   User Data              │   ├──────────────────────────┤
│   (Your malloc'ed mem)   │   │ bk (backward pointer)    │
│                          │   ├──────────────────────────┤
│                          │   │ (unused space)           │
└──────────────────────────┘   └──────────────────────────┘
```

---

## 🔗 ROP Chain Visualization

```
                  STACK BEFORE EXPLOIT
    ┌────────────────────────────────┐
    │         ...                    │
    ├────────────────────────────────┤
    │  Return Address (main+123)     │  ← Normal execution
    ├────────────────────────────────┤
    │  Saved RBP                     │
    ├────────────────────────────────┤
    │  buffer[64]                    │
    └────────────────────────────────┘


                  STACK AFTER EXPLOIT
    ┌────────────────────────────────┐
    │         ...                    │
    ├────────────────────────────────┤ ◄── Overwritten!
    │  system() address              │  ← Step 4: Call system
    ├────────────────────────────────┤
    │  ret gadget                    │  ← Step 3: Stack alignment
    ├────────────────────────────────┤
    │  "/bin/sh" address             │  ← Step 2: Argument
    ├────────────────────────────────┤
    │  pop rdi; ret gadget           │  ← Step 1: Load argument
    ├────────────────────────────────┤
    │  buffer[64]: AAAAAAA...        │  ← Padding to reach RET
    └────────────────────────────────┘

Execution Flow:
1. Function returns → pop rdi; ret
2. RDI = "/bin/sh", ret to next
3. Execute ret (stack alignment for modern glibc)
4. Execute system("/bin/sh") → SHELL! 🐚
```

---

## 📊 Exploitation Difficulty Matrix

```
┌─────────────────────────────────────────────────────────────┐
│                 EXPLOITATION DIFFICULTY                     │
├──────────┬──────────┬──────────┬──────────┬──────────────┤
│ NX       │ Canary   │ PIE      │ RELRO    │ Difficulty   │
├──────────┼──────────┼──────────┼──────────┼──────────────┤
│ ❌ No    │ ❌ No    │ ❌ No    │ ❌ No    │ ⭐ Trivial   │
├──────────┼──────────┼──────────┼──────────┼──────────────┤
│ ✅ Yes   │ ❌ No    │ ❌ No    │ Partial  │ ⭐⭐ Easy    │
├──────────┼──────────┼──────────┼──────────┼──────────────┤
│ ✅ Yes   │ ✅ Yes   │ ❌ No    │ Partial  │ ⭐⭐⭐ Medium│
├──────────┼──────────┼──────────┼──────────┼──────────────┤
│ ✅ Yes   │ ✅ Yes   │ ✅ Yes   │ Partial  │ ⭐⭐⭐⭐ Hard │
├──────────┼──────────┼──────────┼──────────┼──────────────┤
│ ✅ Yes   │ ✅ Yes   │ ✅ Yes   │ Full     │ ⭐⭐⭐⭐⭐    │
│          │          │          │          │ Very Hard    │
└──────────┴──────────┴──────────┴──────────┴──────────────┘

Tips by Difficulty:
⭐ Trivial: Direct shellcode or system call
⭐⭐ Easy: ret2libc, simple ROP chain
⭐⭐⭐ Medium: Leak canary, then ROP
⭐⭐⭐⭐ Hard: Leak PIE + canary + libc, careful ROP
⭐⭐⭐⭐⭐ Very Hard: Multiple stages, creative techniques
```

---

## 🎯 Attack Vectors by Vulnerability

```
┌─────────────────────────────────────────────────────────┐
│               Buffer Overflow                           │
├─────────────────────────────────────────────────────────┤
│                                                         │
│  Vulnerable Code:                                       │
│  ┌──────────────────────────────────────────┐          │
│  │ void vuln() {                            │          │
│  │     char buffer[64];                     │          │
│  │     gets(buffer);  // No bounds check!   │          │
│  │ }                                        │          │
│  └──────────────────────────────────────────┘          │
│                                                         │
│  Exploitation:                                          │
│  • Fill buffer[64]                                      │
│  • Overwrite saved RBP                                  │
│  • Overwrite return address                             │
│  • Point to: shellcode / system / gadgets               │
│                                                         │
└─────────────────────────────────────────────────────────┘

┌─────────────────────────────────────────────────────────┐
│               Format String                             │
├─────────────────────────────────────────────────────────┤
│                                                         │
│  Vulnerable Code:                                       │
│  ┌──────────────────────────────────────────┐          │
│  │ void vuln(char *input) {                 │          │
│  │     printf(input);  // Direct use!       │          │
│  │ }                                        │          │
│  └──────────────────────────────────────────┘          │
│                                                         │
│  Exploitation:                                          │
│  • Read: %p %x %s to leak stack/memory                 │
│  • Write: %n to write to arbitrary address             │
│  • Control: %<offset>$p to access specific stack       │
│                                                         │
└─────────────────────────────────────────────────────────┘

┌─────────────────────────────────────────────────────────┐
│               Heap Overflow                             │
├─────────────────────────────────────────────────────────┤
│                                                         │
│  Vulnerable Code:                                       │
│  ┌──────────────────────────────────────────┐          │
│  │ p1 = malloc(32);                         │          │
│  │ p2 = malloc(32);                         │          │
│  │ read(0, p1, 64);  // Overflow!           │          │
│  └──────────────────────────────────────────┘          │
│                                                         │
│  Exploitation:                                          │
│  • Overflow p1 into p2's metadata                       │
│  • Corrupt chunk size/pointers                          │
│  • Tcache poisoning                                     │
│  • Double free                                          │
│                                                         │
└─────────────────────────────────────────────────────────┘
```

---

## 🔍 Analysis Workflow Example

```
$ python pwn_analyzer.py challenge_binary

🔥 PWN BINARY ANALYZER 🔥

📋 Basic Information
┌────────────────────┬─────────────────────┐
│ Architecture       │ x86-64 (64-bit)     │
│ Stripped           │ ❌ Yes              │
└────────────────────┴─────────────────────┘

🛡️  Security Mitigations
┌────────────────────┬─────────────────────┐
│ RELRO              │ ⚠️  Partial         │  ← GOT writable!
│ Canary             │ ❌ Disabled         │  ← Easy overflow!
│ NX                 │ ✅ Enabled          │  ← Need ROP
│ PIE                │ ❌ Disabled         │  ← Fixed addresses
└────────────────────┴─────────────────────┘

Decision: Use ret2libc attack
         • No canary = easy overflow
         • No PIE = fixed addresses
         • Partial RELRO = can overwrite GOT
         • NX enabled = need ROP, no shellcode

📊 GOT Entries
┌────────────────────┬─────────────────────┐
│ puts               │ 0x601018            │  ← Target for leak!
│ system             │ 0x601020            │
└────────────────────┴─────────────────────┘

🔗 ROP Gadgets
┌────────────────────┬─────────────────────┐
│ 0x401234           │ pop rdi; ret        │  ← Perfect!
│ 0x401235           │ ret                 │  ← For alignment
└────────────────────┴─────────────────────┘

Plan:
1. Find buffer offset
2. Leak libc via puts(puts_got)
3. Calculate system() address
4. Call system("/bin/sh")
```

---

## 🎓 Learning Path

```
Level 1: Basics
├── Understand ELF format
├── Learn assembly (x86/x64)
├── Use GDB effectively
└── ✅ Master tool usage

Level 2: Simple Exploits
├── Buffer overflow (no protections)
├── Shellcode injection
├── ret2win challenges
└── ✅ Complete pwnable.kr basics

Level 3: Intermediate
├── ret2libc attacks
├── Basic ROP chains
├── Format string exploits
└── ✅ Complete ROPemporium

Level 4: Advanced Protections
├── Bypass ASLR (information leaks)
├── Bypass stack canaries
├── Advanced ROP (SROP, ret2csu)
└── ✅ Solve medium CTF challenges

Level 5: Heap Exploitation
├── Tcache attacks
├── Fastbin dup
├── Unsorted bin attack
└── ✅ Complete how2heap challenges

Level 6: Expert
├── Kernel exploitation
├── Browser exploitation
├── VM escape
└── 🏆 Win CTF competitions!
```

---

## 💡 Quick Tips

### Before You Start
```
✅ Run: python pwn_analyzer.py binary
✅ Check: file binary && checksec binary
✅ Test: Run binary locally first
✅ Read: Any available source code
✅ Understand: What the binary does
```

### During Exploitation
```
✅ Test locally: Much faster iteration
✅ Use pwntools: Don't reinvent the wheel
✅ Add logging: context.log_level = 'debug'
✅ Save output: Keep track of leaks/attempts
✅ Be patient: Exploitation takes time
```

### When Stuck
```
✅ Re-read output: Often miss details
✅ Check basics: Endianness, alignment, offsets
✅ Google error: Someone faced it before
✅ Ask community: Discord, IRC, forums
✅ Take a break: Fresh eyes help
```

---

Happy Pwning! 🔥🎯

Remember: 
- Practice makes perfect
- Every binary is different
- Creativity is key
- Have fun! 😊
