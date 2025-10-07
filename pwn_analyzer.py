#!/usr/bin/env python3
"""
PWN Binary Analyzer - CTF Tool
A comprehensive binary analysis tool for pwn challenges
"""

import sys
import os
from pwn import *
from capstone import *
from elftools.elf.elffile import ELFFile
from elftools.elf.sections import SymbolTableSection
from elftools.elf.relocation import RelocationSection
from elftools.elf.dynamic import DynamicSection
import argparse
from rich.console import Console
from rich.table import Table
from rich.panel import Panel
from rich.columns import Columns
from rich.text import Text
from rich.tree import Tree
from rich import box
import struct

console = Console()

class BinaryAnalyzer:
    def __init__(self, binary_path):
        self.binary_path = binary_path
        self.elf = ELF(binary_path, checksec=False)
        self.symbol_map = {}  # Address to symbol name mapping
        self.reverse_symbol_map = {}  # Symbol name to address
        self.binary_file = open(binary_path, 'rb')  # Keep file open
        self.elffile = ELFFile(self.binary_file)
        self._load_sections()
        self._build_symbol_maps()
    
    def __del__(self):
        """Cleanup: close file when object is destroyed"""
        if hasattr(self, 'binary_file') and self.binary_file:
            self.binary_file.close()
            
    def _load_sections(self):
        """Load important sections from the binary"""
        self.sections = {}
        for section in self.elffile.iter_sections():
            self.sections[section.name] = section
                
    def _build_symbol_maps(self):
        """Build symbol address mapping for better disassembly"""
        # Add symbols from pwntools ELF
        for name, addr in self.elf.symbols.items():
            self.symbol_map[addr] = name
            self.reverse_symbol_map[name] = addr
            
        # Add PLT entries
        for name, addr in self.elf.plt.items():
            self.symbol_map[addr] = f"{name}@plt"
            self.reverse_symbol_map[f"{name}@plt"] = addr
            
        # Add GOT entries
        for name, addr in self.elf.got.items():
            self.symbol_map[addr] = f"{name}@got"
            
    def _resolve_symbol(self, address):
        """Resolve address to symbol name if possible"""
        if address in self.symbol_map:
            return self.symbol_map[address]
        return None
                
    def print_header(self):
        """Print beautiful header with file info"""
        title = Text("🔥 PWN BINARY ANALYZER 🔥", style="bold red")
        console.print(Panel(title, expand=False, border_style="red"))
        console.print()
        
    def analyze_basic_info(self):
        """Analyze and display basic binary information"""
        table = Table(title="📋 Basic Information", box=box.ROUNDED, show_header=True, 
                     header_style="bold cyan")
        table.add_column("Property", style="yellow", width=20)
        table.add_column("Value", style="green")
        
        # File path
        table.add_row("File", os.path.basename(self.binary_path))
        
        # Architecture
        arch_map = {
            'i386': 'x86 (32-bit)',
            'amd64': 'x86-64 (64-bit)',
            'arm': 'ARM',
            'aarch64': 'ARM64',
            'mips': 'MIPS'
        }
        arch = arch_map.get(self.elf.arch, self.elf.arch)
        table.add_row("Architecture", arch)
        
        # Bits
        table.add_row("Bits", str(self.elf.bits))
        
        # Endianness
        table.add_row("Endianness", self.elf.endian)
        
        # Stripped
        is_stripped = "❌ Yes (Stripped)" if self.is_stripped() else "✅ No (Not Stripped)"
        table.add_row("Stripped", is_stripped)
        
        # Entry point
        table.add_row("Entry Point", hex(self.elf.entry))
        
        # File type
        file_type = self.elffile.header['e_type']
        table.add_row("Type", file_type)
        
        console.print(table)
        console.print()
        
    def is_stripped(self):
        """Check if binary is stripped"""
        return '.symtab' not in self.sections
        
    def analyze_protections(self):
        """Analyze and display security mitigations"""
        table = Table(title="🛡️  Security Mitigations", box=box.ROUNDED, show_header=True,
                     header_style="bold magenta")
        table.add_column("Protection", style="yellow", width=20)
        table.add_column("Status", style="white")
        table.add_column("Description", style="dim")
        
        # RELRO
        relro = self.elf.relro
        if relro == "Full":
            status = "✅ Full RELRO"
            desc = "GOT is read-only"
        elif relro == "Partial":
            status = "⚠️  Partial RELRO"
            desc = "GOT is writable"
        else:
            status = "❌ No RELRO"
            desc = "No RELRO protection"
        table.add_row("RELRO", status, desc)
        
        # Stack Canary
        canary = self.elf.canary
        status = "✅ Enabled" if canary else "❌ Disabled"
        desc = "Stack buffer overflow protection" if canary else "Vulnerable to buffer overflow"
        table.add_row("Stack Canary", status, desc)
        
        # NX (No Execute)
        nx = self.elf.nx
        status = "✅ Enabled" if nx else "❌ Disabled"
        desc = "Stack is not executable" if nx else "Stack is executable (shellcode possible)"
        table.add_row("NX (DEP)", status, desc)
        
        # PIE (Position Independent Executable)
        pie = self.elf.pie
        status = "✅ Enabled" if pie else "❌ Disabled"
        desc = "ASLR for executable" if pie else "Fixed addresses"
        table.add_row("PIE", status, desc)
        
        # RPATH/RUNPATH
        rpath = self.elf.runpath if hasattr(self.elf, 'runpath') else None
        status = "⚠️  Present" if rpath else "✅ Not Present"
        desc = str(rpath) if rpath else "No custom library paths"
        table.add_row("RUNPATH", status, desc)
        
        console.print(table)
        console.print()
        
    def analyze_got_plt(self):
        """Analyze GOT and PLT entries"""
        got_table = Table(title="📊 GOT (Global Offset Table) Entries", 
                         box=box.ROUNDED, show_header=True, header_style="bold blue")
        got_table.add_column("Function", style="cyan", width=30)
        got_table.add_column("GOT Address", style="yellow")
        got_table.add_column("PLT Address", style="green")
        
        # Get GOT entries
        if hasattr(self.elf, 'got') and self.elf.got:
            for func, addr in sorted(self.elf.got.items()):
                plt_addr = self.elf.plt.get(func, "N/A")
                plt_str = hex(plt_addr) if plt_addr != "N/A" else "N/A"
                got_table.add_row(func, hex(addr), plt_str)
                
        if got_table.row_count > 0:
            console.print(got_table)
        else:
            console.print("[yellow]No GOT entries found (statically linked?)[/yellow]")
        console.print()
        
    def analyze_symbols(self):
        """Analyze and display symbols"""
        if self.is_stripped():
            console.print("[yellow]⚠️  Binary is stripped - Limited symbol information available[/yellow]")
            console.print()
            return
            
        table = Table(title="🔤 Symbol Table", box=box.ROUNDED, show_header=True,
                     header_style="bold green")
        table.add_column("Name", style="cyan", width=40)
        table.add_column("Address", style="yellow")
        table.add_column("Type", style="magenta")
        table.add_column("Size", style="green")
        
        symbols = self.elf.symbols
        interesting_symbols = []
        
        for sym_name, addr in symbols.items():
            # Filter interesting symbols
            if not sym_name.startswith('_') or sym_name in ['_start', '_init', '_fini']:
                interesting_symbols.append((sym_name, addr))
                
        # Sort by address
        interesting_symbols.sort(key=lambda x: x[1])
        
        count = 0
        for sym_name, addr in interesting_symbols[:50]:  # Limit to 50
            # Try to get size and type
            size = "N/A"
            sym_type = "FUNC"
            table.add_row(sym_name, hex(addr), sym_type, str(size))
            count += 1
            
        if count == 0:
            console.print("[yellow]No interesting symbols found[/yellow]")
        else:
            console.print(table)
            if len(interesting_symbols) > 50:
                console.print(f"[dim]... and {len(interesting_symbols) - 50} more symbols[/dim]")
        console.print()
        
    def find_gadgets(self, limit=30):
        """Find ROP gadgets in the binary"""
        console.print("[bold cyan]🔗 ROP Gadgets[/bold cyan]")
        console.print("[dim]Searching for useful gadgets...[/dim]")
        console.print()
        
        try:
            # Use ROPgadget or manual search
            gadgets = self._find_rop_gadgets(limit)
            
            if gadgets:
                table = Table(box=box.ROUNDED, show_header=True, header_style="bold red")
                table.add_column("Address", style="yellow", width=18)
                table.add_column("Gadget", style="green", width=60)
                
                for addr, gadget in gadgets[:limit]:
                    table.add_row(hex(addr), gadget)
                    
                console.print(table)
            else:
                console.print("[yellow]No gadgets found[/yellow]")
                
        except Exception as e:
            console.print(f"[red]Error finding gadgets: {e}[/red]")
            
        console.print()
        
    def _find_rop_gadgets(self, limit=30):
        """Find common ROP gadgets with improved search"""
        gadgets = []
        gadget_set = set()  # Track unique gadgets
        
        # Get executable sections
        exec_sections = ['.text', '.plt', '.init', '.fini']
        
        for section_name in exec_sections:
            if section_name not in self.sections:
                continue
                
            section = self.sections[section_name]
            data = section.data()
            base_addr = section['sh_addr']
            
            if len(data) == 0:
                continue
            
            # Initialize Capstone disassembler
            if self.elf.arch == 'i386':
                md = Cs(CS_ARCH_X86, CS_MODE_32)
            elif self.elf.arch == 'amd64':
                md = Cs(CS_ARCH_X86, CS_MODE_64)
            else:
                continue
                
            md.detail = True
            
            # Different ending bytes for gadgets
            ending_bytes = [
                b'\xc3',           # ret
                b'\xc2',           # ret imm16
                b'\xcb',           # retf
                b'\xca',           # retf imm16
            ]
            
            # Search for gadgets
            for end_byte in ending_bytes:
                for i in range(len(data)):
                    if data[i:i+1] == end_byte:
                        # Try to disassemble backwards (1 to 15 bytes)
                        for back in range(1, min(16, i + 2)):
                            try:
                                start = max(0, i - back + 1)
                                end = min(len(data), i + 2)  # Include ret instruction
                                chunk = data[start:end]
                                
                                instructions = list(md.disasm(chunk, base_addr + start))
                                
                                # Check if we got valid instructions ending with ret
                                if len(instructions) > 0:
                                    last_ins = instructions[-1]
                                    if last_ins.mnemonic in ['ret', 'retf']:
                                        # Build gadget string
                                        gadget_str = "; ".join([f"{ins.mnemonic} {ins.op_str}".strip() for ins in instructions])
                                        addr = base_addr + start
                                        
                                        # Avoid duplicates
                                        key = (addr, gadget_str)
                                        if key not in gadget_set and len(instructions) <= 8:  # Max 8 instructions
                                            gadget_set.add(key)
                                            gadgets.append((addr, gadget_str))
                                        break
                            except:
                                continue
        
        # Sort by usefulness and address
        def gadget_score(g):
            addr, gadget = g
            score = 0
            
            # Prioritize useful gadgets
            useful_patterns = [
                'pop rdi', 'pop rsi', 'pop rdx', 'pop rax', 'pop rcx', 'pop r8', 'pop r9',
                'pop eax', 'pop ebx', 'pop ecx', 'pop edx', 'pop esi', 'pop edi', 'pop ebp',
                'syscall', 'int 0x80', 'xor', 'mov',
                'leave', 'add rsp', 'sub rsp'
            ]
            
            for pattern in useful_patterns:
                if pattern in gadget.lower():
                    score += 100
                    
            # Shorter gadgets are better
            score -= len(gadget.split(';')) * 2
            
            return -score  # Negative for reverse sort
        
        gadgets.sort(key=gadget_score)
        
        return gadgets[:limit * 3]  # Return more for filtering
        
    def disassemble_text(self, limit=50):
        """Disassemble .text section with symbol resolution"""
        console.print("[bold cyan]📜 Disassembly (.text section)[/bold cyan]")
        console.print()
        
        if '.text' not in self.sections:
            console.print("[red]No .text section found[/red]")
            return
            
        text_section = self.sections['.text']
        data = text_section.data()
        base_addr = text_section['sh_addr']
        
        # Initialize Capstone
        if self.elf.arch == 'i386':
            md = Cs(CS_ARCH_X86, CS_MODE_32)
        elif self.elf.arch == 'amd64':
            md = Cs(CS_ARCH_X86, CS_MODE_64)
        else:
            console.print(f"[yellow]Disassembly not supported for {self.elf.arch}[/yellow]")
            return
            
        md.detail = True
        
        table = Table(box=box.SIMPLE, show_header=True, header_style="bold magenta")
        table.add_column("Address", style="yellow", width=18)
        table.add_column("Bytes", style="dim", width=20)
        table.add_column("Instruction", style="green", width=60)
        
        count = 0
        for instruction in md.disasm(data[:2000], base_addr):  # First 2000 bytes
            if count >= limit:
                break
                
            bytes_str = " ".join([f"{b:02x}" for b in instruction.bytes])
            
            # Build instruction string with symbol resolution
            instr_str = instruction.mnemonic
            
            # Resolve symbols in operands for call/jmp instructions
            if instruction.op_str:
                op_str = instruction.op_str
                
                # Try to parse and resolve addresses
                if instruction.mnemonic in ['call', 'jmp', 'je', 'jne', 'jg', 'jl', 'jge', 'jle', 'ja', 'jb']:
                    try:
                        # Check if operand is a hex address
                        if '0x' in op_str:
                            addr_str = op_str.split('0x')[1].split()[0].strip()
                            target_addr = int(addr_str, 16)
                            symbol = self._resolve_symbol(target_addr)
                            if symbol:
                                op_str = f"{hex(target_addr)} <{symbol}>"
                    except:
                        pass
                        
                instr_str += f" {op_str}"
            
            # Mark function starts
            symbol = self._resolve_symbol(instruction.address)
            if symbol:
                instr_str = f"[bold cyan]{symbol}:[/bold cyan]\n    {instr_str}"
            
            table.add_row(
                hex(instruction.address),
                bytes_str,
                instr_str
            )
            count += 1
            
        console.print(table)
        console.print(f"[dim]Showing first {count} instructions...[/dim]")
        console.print()
    
    def disassemble_function(self, function_name, limit=100):
        """Disassemble a specific function with symbol resolution"""
        console.print(f"[bold cyan]📜 Disassembly of function '{function_name}'[/bold cyan]")
        console.print()
        
        # Find function address
        func_addr = None
        if function_name in self.elf.symbols:
            func_addr = self.elf.symbols[function_name]
        elif function_name in self.reverse_symbol_map:
            func_addr = self.reverse_symbol_map[function_name]
        
        if func_addr is None:
            console.print(f"[red]Function '{function_name}' not found[/red]")
            return
        
        console.print(f"[green]Function Address: {hex(func_addr)}[/green]")
        console.print()
        
        if '.text' not in self.sections:
            console.print("[red]No .text section found[/red]")
            return
        
        text_section = self.sections['.text']
        data = text_section.data()
        base_addr = text_section['sh_addr']
        
        # Calculate offset
        offset = func_addr - base_addr
        if offset < 0 or offset >= len(data):
            console.print(f"[red]Function address outside .text section[/red]")
            return
        
        # Initialize Capstone
        if self.elf.arch == 'i386':
            md = Cs(CS_ARCH_X86, CS_MODE_32)
        elif self.elf.arch == 'amd64':
            md = Cs(CS_ARCH_X86, CS_MODE_64)
        else:
            console.print(f"[yellow]Disassembly not supported for {self.elf.arch}[/yellow]")
            return
        
        md.detail = True
        
        table = Table(box=box.SIMPLE, show_header=True, header_style="bold magenta")
        table.add_column("Address", style="yellow", width=18)
        table.add_column("Bytes", style="dim", width=20)
        table.add_column("Instruction", style="green", width=60)
        
        count = 0
        for instruction in md.disasm(data[offset:offset+500], func_addr):
            if count >= limit:
                break
            
            # Stop at ret or next function
            if instruction.mnemonic == 'ret' and count > 0:
                # Add ret instruction and stop
                bytes_str = " ".join([f"{b:02x}" for b in instruction.bytes])
                instr_str = f"{instruction.mnemonic} {instruction.op_str}".strip()
                table.add_row(hex(instruction.address), bytes_str, instr_str)
                count += 1
                break
            
            bytes_str = " ".join([f"{b:02x}" for b in instruction.bytes])
            
            # Build instruction string with symbol resolution
            instr_str = instruction.mnemonic
            if instruction.op_str:
                op_str = instruction.op_str
                
                # Resolve symbols for call/jmp
                if instruction.mnemonic in ['call', 'jmp', 'je', 'jne', 'jg', 'jl', 'jge', 'jle', 'ja', 'jb', 'jae', 'jbe']:
                    try:
                        if '0x' in op_str:
                            addr_str = op_str.split('0x')[1].split()[0].strip()
                            target_addr = int(addr_str, 16)
                            symbol = self._resolve_symbol(target_addr)
                            if symbol:
                                op_str = f"{hex(target_addr)} <{symbol}>"
                    except:
                        pass
                
                instr_str += f" {op_str}"
            
            table.add_row(hex(instruction.address), bytes_str, instr_str)
            count += 1
        
        console.print(table)
        console.print(f"[dim]Disassembled {count} instructions[/dim]")
        console.print()
        
    def analyze_memory_layout(self):
        """Show memory layout for functions"""
        console.print("[bold cyan]🗺️  Memory Layout Overview[/bold cyan]")
        console.print()
        
        # Create a visual tree of memory segments
        tree = Tree("📍 Memory Segments", style="bold blue")
        
        # Iterate through program headers
        for segment in self.elffile.iter_segments():
            seg_type = segment['p_type']
            if seg_type == 'PT_LOAD':
                vaddr = segment['p_vaddr']
                memsz = segment['p_memsz']
                flags = segment['p_flags']
                
                # Determine permissions
                perms = ""
                perms += "R" if flags & 4 else "-"
                perms += "W" if flags & 2 else "-"
                perms += "X" if flags & 1 else "-"
                
                seg_info = f"{hex(vaddr)}-{hex(vaddr + memsz)} [{perms}] Size: {hex(memsz)}"
                
                segment_node = tree.add(f"[green]LOAD Segment: {seg_info}[/green]")
                
                # Find sections in this segment
                for section in self.elffile.iter_sections():
                    if section['sh_addr'] >= vaddr and section['sh_addr'] < vaddr + memsz:
                        if section.name:
                            sec_info = f"{section.name} @ {hex(section['sh_addr'])} (size: {hex(section['sh_size'])})"
                            segment_node.add(f"[yellow]{sec_info}[/yellow]")
                            
        console.print(tree)
        console.print()
        
    def analyze_function_stack_layout(self, function_name='main'):
        """Analyze stack layout for a specific function in the binary"""
        console.print(f"[bold cyan]📚 Stack Frame Analysis for '{function_name}'[/bold cyan]")
        console.print()
        
        # Try to find the function
        func_addr = None
        if function_name in self.elf.symbols:
            func_addr = self.elf.symbols[function_name]
        elif function_name in self.reverse_symbol_map:
            func_addr = self.reverse_symbol_map[function_name]
        
        if func_addr is None:
            console.print(f"[yellow]Function '{function_name}' not found, showing generic layout[/yellow]")
            self.show_stack_frame_example()
            return
        
        console.print(f"[green]Function Address: {hex(func_addr)}[/green]")
        console.print()
        
        # Disassemble function to analyze stack frame
        if '.text' not in self.sections:
            console.print("[red]No .text section found[/red]")
            return
        
        text_section = self.sections['.text']
        text_data = text_section.data()
        text_base = text_section['sh_addr']
        
        # Calculate offset into .text section
        offset = func_addr - text_base
        if offset < 0 or offset >= len(text_data):
            console.print(f"[red]Function address outside .text section[/red]")
            return
        
        # Initialize disassembler
        if self.elf.arch == 'i386':
            md = Cs(CS_ARCH_X86, CS_MODE_32)
            ptr_size = 4
        elif self.elf.arch == 'amd64':
            md = Cs(CS_ARCH_X86, CS_MODE_64)
            ptr_size = 8
        else:
            console.print(f"[yellow]Architecture {self.elf.arch} not supported[/yellow]")
            return
        
        md.detail = True
        
        # Analyze function prologue
        instructions = list(md.disasm(text_data[offset:offset+100], func_addr))
        
        stack_alloc = 0
        local_vars = []
        saved_regs = []
        has_frame_pointer = False
        
        for i, ins in enumerate(instructions[:20]):  # Analyze first 20 instructions
            # Look for stack allocation
            if ins.mnemonic == 'sub' and ('rsp' in ins.op_str or 'esp' in ins.op_str):
                try:
                    # Extract stack size
                    parts = ins.op_str.split(',')
                    if len(parts) >= 2:
                        stack_str = parts[1].strip()
                        stack_alloc = int(stack_str, 16) if '0x' in stack_str else int(stack_str)
                except:
                    pass
            
            # Check for frame pointer setup
            if ins.mnemonic == 'push' and ('rbp' in ins.op_str or 'ebp' in ins.op_str):
                has_frame_pointer = True
                saved_regs.append('rbp/ebp')
            
            if ins.mnemonic == 'mov' and 'rbp, rsp' in ins.op_str or 'ebp, esp' in ins.op_str:
                has_frame_pointer = True
            
            # Track other saved registers
            if ins.mnemonic == 'push' and ins.op_str not in ['rbp', 'ebp']:
                saved_regs.append(ins.op_str)
        
        # Build stack layout visualization
        layout_lines = []
        layout_lines.append("[bold]Higher Memory Addresses[/bold]")
        layout_lines.append("┌─────────────────────────────────────┐")
        layout_lines.append("│ [dim]Previous Stack Frame[/dim]            │")
        layout_lines.append("├─────────────────────────────────────┤")
        
        current_offset = 0
        
        if has_frame_pointer:
            layout_lines.append(f"│ [yellow]Saved RBP/EBP[/yellow] ({ptr_size} bytes)     │  ← Frame Pointer")
            layout_lines.append("├─────────────────────────────────────┤")
            current_offset += ptr_size
        
        layout_lines.append(f"│ [red]Return Address[/red] ({ptr_size} bytes)     │  🎯 PWN TARGET!")
        layout_lines.append("├─────────────────────────────────────┤")
        current_offset += ptr_size
        
        if saved_regs:
            for reg in saved_regs[:5]:  # Show first 5 saved registers
                layout_lines.append(f"│ [cyan]Saved {reg}[/cyan] ({ptr_size} bytes)          │")
            if len(saved_regs) > 5:
                layout_lines.append(f"│ [cyan]... {len(saved_regs)-5} more registers[/cyan]     │")
            layout_lines.append("├─────────────────────────────────────┤")
        
        if stack_alloc > 0:
            layout_lines.append(f"│ [magenta]Local Variables[/magenta] ({stack_alloc} bytes)  │  ← Stack Space")
            layout_lines.append("│ [dim](buffers, arrays, locals)[/dim]        │")
            layout_lines.append("├─────────────────────────────────────┤")
        
        if self.elf.canary:
            layout_lines.append("│ [green]Stack Canary[/green] (8 bytes)          │  ⚠️  Protection!")
            layout_lines.append("├─────────────────────────────────────┤")
        
        layout_lines.append("│ [dim]Current Stack Pointer (RSP/ESP)[/dim] │")
        layout_lines.append("└─────────────────────────────────────┘")
        layout_lines.append("[bold]Lower Memory Addresses[/bold]")
        
        stack_viz = "\n".join(layout_lines)
        console.print(Panel(stack_viz, border_style="blue", title=f"Stack Frame: {function_name}"))
        
        # Show summary
        console.print()
        console.print("[bold]Stack Frame Summary:[/bold]")
        console.print(f"  • Stack Allocation: [cyan]{stack_alloc}[/cyan] bytes")
        console.print(f"  • Frame Pointer: [cyan]{'Yes' if has_frame_pointer else 'No'}[/cyan]")
        console.print(f"  • Saved Registers: [cyan]{len(saved_regs)}[/cyan]")
        console.print(f"  • Stack Canary: [cyan]{'Enabled' if self.elf.canary else 'Disabled'}[/cyan]")
        
        if stack_alloc > 0:
            console.print()
            console.print(f"[bold yellow]💡 Exploitation Tip:[/bold yellow]")
            if not self.elf.canary:
                offset_to_ret = stack_alloc + (ptr_size if has_frame_pointer else 0)
                console.print(f"  Buffer overflow offset to return address: ~[red]{offset_to_ret}[/red] bytes")
                console.print(f"  Pattern: cyclic({offset_to_ret + 20}) to find exact offset")
            else:
                console.print(f"  Stack canary is enabled - need to leak it first!")
        
        console.print()
    
    def show_stack_frame_example(self):
        """Show example stack frame layout"""
        stack_layout = """
        [bold]Higher Memory Addresses[/bold]
        ┌─────────────────────────┐
        │   [cyan]Command Line Args[/cyan]    │  ← argc, argv, envp
        ├─────────────────────────┤
        │  [yellow]Saved RBP (Base)[/yellow]   │  ← Previous frame pointer
        ├─────────────────────────┤
        │  [red]Return Address[/red]      │  ← Where to return after function
        ├─────────────────────────┤
        │  [magenta]Local Variables[/magenta]    │
        ├─────────────────────────┤
        │  [blue]Buffer (if any)[/blue]     │  ← Overflow target!
        ├─────────────────────────┤
        │  [cyan]Stack Canary[/cyan]        │  ← Security check (if enabled)
        └─────────────────────────┘
        [bold]Lower Memory Addresses[/bold]
        """
        
        console.print(Panel(stack_layout, border_style="blue", title="Generic Stack Frame"))
        console.print()
        
    def show_heap_layout(self):
        """Show heap layout and tcache structure"""
        console.print("[bold cyan]🏗️  Heap Memory Layout (glibc ptmalloc2)[/bold cyan]")
        console.print()
        
        # Tcache structure
        tcache_info = """
        [bold magenta]Tcache (Thread Cache) Structure:[/bold magenta]
        
        The tcache is a per-thread cache introduced in glibc 2.26 for faster allocations.
        
        [bold]tcache_perthread_struct:[/bold]
        ┌──────────────────────────────────────┐
        │  counts[64]                          │  ← Number of chunks in each bin
        │  uint16_t counts[TCACHE_MAX_BINS]    │     (max 7 chunks per bin)
        ├──────────────────────────────────────┤
        │  entries[64]                         │  ← Pointers to first chunk in each bin
        │  tcache_entry *entries[TCACHE_MAX]   │     (sizes: 24-1032 bytes on x64)
        └──────────────────────────────────────┘
        
        [bold green]tcache_entry (Free Chunk):[/bold green]
        ┌──────────────────────────────────────┐
        │  next                                │  ← Pointer to next free chunk
        │  (struct tcache_entry *)             │     (in same size bin)
        ├──────────────────────────────────────┤
        │  key (for double-free check)         │  ← Pointer to tcache_perthread_struct
        └──────────────────────────────────────┘
        
        [bold yellow]Heap Chunk Structure:[/bold yellow]
        ┌──────────────────────────────────────┐
        │  prev_size                           │  ← Size of previous chunk (if free)
        ├──────────────────────────────────────┤
        │  size | A | M | P                   │  ← Chunk size + flags
        │   A: NON_MAIN_ARENA                  │     (P=prev_in_use, M=mmap, A=arena)
        │   M: IS_MMAPPED                      │
        │   P: PREV_INUSE                      │
        ├──────────────────────────────────────┤
        │  User Data / next ptr (if free)      │  ← Your malloc'd memory
        │  ...                                 │
        └──────────────────────────────────────┘
        
        [bold red]Common Heap Exploitation Techniques:[/bold red]
        • Tcache Poisoning - Overwrite 'next' pointer in tcache
        • Double Free - Free same chunk twice to corrupt tcache
        • Tcache Dup - Duplicate chunks in tcache for arbitrary write
        • House of Spirit - Fake chunk to get arbitrary allocation
        • Unsorted Bin Attack - Leak libc through unsorted bin
        """
        
        console.print(Panel(tcache_info, border_style="magenta", title="Heap & Tcache"))
        console.print()
        
    def show_sections(self):
        """Display all sections"""
        table = Table(title="📑 Section Headers", box=box.ROUNDED, show_header=True,
                     header_style="bold yellow")
        table.add_column("Name", style="cyan", width=20)
        table.add_column("Address", style="yellow")
        table.add_column("Size", style="green")
        table.add_column("Offset", style="magenta")
        table.add_column("Flags", style="blue")
        
        for section in self.elffile.iter_sections():
            if section.name:
                flags = ""
                sh_flags = section['sh_flags']
                flags += "W" if sh_flags & 0x1 else "-"
                flags += "A" if sh_flags & 0x2 else "-"
                flags += "X" if sh_flags & 0x4 else "-"
                
                table.add_row(
                    section.name,
                    hex(section['sh_addr']),
                    hex(section['sh_size']),
                    hex(section['sh_offset']),
                    flags
                )
                
        console.print(table)
        console.print()
        
    def full_analysis(self, target_function='main'):
        """Perform full analysis"""
        self.print_header()
        self.analyze_basic_info()
        self.analyze_protections()
        self.show_sections()
        self.analyze_got_plt()
        self.analyze_symbols()
        self.disassemble_text()
        self.find_gadgets()
        self.analyze_memory_layout()
        self.analyze_function_stack_layout(target_function)
        self.show_heap_layout()


def main():
    parser = argparse.ArgumentParser(
        description="🔥 PWN Binary Analyzer - Comprehensive CTF Binary Analysis Tool",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python pwn_analyzer.py binary_file           # Full analysis
  python pwn_analyzer.py binary_file -b        # Basic info only
  python pwn_analyzer.py binary_file -s        # Security mitigations only
  python pwn_analyzer.py binary_file -g 50     # Show 50 ROP gadgets
  python pwn_analyzer.py binary_file -d 100    # Disassemble 100 instructions
  python pwn_analyzer.py binary_file --stack main  # Analyze main's stack frame
  python pwn_analyzer.py binary_file --func vuln   # Analyze vuln function
  python pwn_analyzer.py binary_file --ai      # AI-powered exploit generation
        """
    )
    
    parser.add_argument('binary', help='Path to binary file to analyze')
    parser.add_argument('-b', '--basic', action='store_true', help='Show only basic info')
    parser.add_argument('-s', '--security', action='store_true', help='Show only security mitigations')
    parser.add_argument('-g', '--gadgets', type=int, metavar='N', help='Find N ROP gadgets')
    parser.add_argument('-d', '--disasm', type=int, metavar='N', help='Disassemble N instructions')
    parser.add_argument('--got', action='store_true', help='Show GOT/PLT entries')
    parser.add_argument('--stack', metavar='FUNC', nargs='?', const='main', help='Show stack frame layout for function (default: main)')
    parser.add_argument('--func', metavar='NAME', help='Analyze specific function')
    parser.add_argument('--heap', action='store_true', help='Show heap/tcache layout')
    parser.add_argument('--sections', action='store_true', help='Show all sections')
    parser.add_argument('--ai', action='store_true', help='AI-powered exploit generation')
    
    args = parser.parse_args()
    
    # Check if file exists
    if not os.path.exists(args.binary):
        console.print(f"[red]Error: File '{args.binary}' not found![/red]")
        sys.exit(1)
    
    # AI mode
    if args.ai:
        try:
            from ai_exploit_generator import AIExploitHelper
            assistant = AIExploitHelper(args.binary)
            assistant.interactive_mode()
            return
        except ImportError as e:
            console.print(f"[red]Error: Could not import AI module: {e}[/red]")
            console.print("[yellow]Make sure ai_exploit_generator.py is in the same directory[/yellow]")
            sys.exit(1)
        
    try:
        analyzer = BinaryAnalyzer(args.binary)
        
        # If no specific flag, do full analysis
        if not any([args.basic, args.security, args.gadgets, args.disasm, 
                   args.got, args.stack, args.func, args.heap, args.sections]):
            target_func = 'main'
            # Try to find common vulnerable function names
            for func_name in ['vuln', 'vulnerable', 'pwn', 'main']:
                if func_name in analyzer.elf.symbols:
                    target_func = func_name
                    break
            analyzer.full_analysis(target_func)
        else:
            analyzer.print_header()
            
            if args.basic:
                analyzer.analyze_basic_info()
                
            if args.security:
                analyzer.analyze_protections()
                
            if args.sections:
                analyzer.show_sections()
                
            if args.got:
                analyzer.analyze_got_plt()
                analyzer.analyze_symbols()
                
            if args.disasm:
                analyzer.disassemble_text(limit=args.disasm)
                
            if args.gadgets:
                analyzer.find_gadgets(limit=args.gadgets)
                
            if args.stack:
                analyzer.analyze_function_stack_layout(args.stack)
                
            if args.func:
                analyzer.analyze_function_stack_layout(args.func)
                analyzer.disassemble_function(args.func)
                
            if args.heap:
                analyzer.show_heap_layout()
                analyzer.analyze_got_plt()
                analyzer.analyze_symbols()
                
            if args.disasm:
                analyzer.disassemble_text(limit=args.disasm)
                
            if args.gadgets:
                analyzer.find_gadgets(limit=args.gadgets)
                
            if args.stack:
                analyzer.analyze_memory_layout()
                analyzer.show_stack_frame_example()
                
            if args.heap:
                analyzer.show_heap_layout()
                
    except Exception as e:
        console.print(f"[red]Error analyzing binary: {e}[/red]")
        import traceback
        traceback.print_exc()
        sys.exit(1)


if __name__ == '__main__':
    main()
